# Analiza, čišćenje i priprema podataka (Preprocesovanje i Feature Engineering)

## 1. Pregled izvornih skupova podataka
Za potrebe izrade modela za kratkoročnu prognozu potrošnje električne energije korišćena su dva skupa istorijskih podataka za period od početka 2018. do avgusta 2021. godine:

1. **Podaci o potrošnji električne energije (`Load`):** Merenja zabeležena u petominutnoj rezoluciji, organizovana u mesečne podfoldere oblika `YYYYMM`.
2. **Meteorološki podaci (`Weather`):** Istorijski meteorološki parametri zabeleženi na satnom nivou za isti vremenski period.

Budući da je cilj zadatka prognoza potrošnje u **satnoj rezoluciji za period od 1 do 7 dana (najviše 168 sati)**, prvi ključni korak bio je čišćenje petominutnih merenja i njihovo svođenje na satni nivo, uz naknadno spajanje sa meteorološkim podacima.

---

## 2. Čišćenje i agregacija podataka o potrošnji (5 min $\rightarrow$ 1 h)
Pre agregacije izvršena je standardizacija vremenskih oznaka (sortiranje po vremenu, uklanjanje vremenske zone i brisanje duplikata uz zadržavanje prvog pojavljivanja) i reindeksiranje na potpunu petominutnu vremensku mrežu kako bi svi nedostajući intervali eksplicitno bili označeni kao `NaN`.

Primenjeni su sledeći koraci čišćenja i obrade:
* **Anomalije i negativne vrednosti:** Sva merenja gde je vrednost potrošnje bila negativna (`Load < 0`) tretirana su kao greške senzora i zamenjena vrednošću `NaN` pre računanja proseka.
* **Kratka interpolacija na petominutnom nivou:** Za kratke prekide do 30 minuta (najviše 6 uzastopnih petominutnih intervala) primenjena je linearna interpolacija po vremenu.
* **Satna agregacija (`mean`) uz kontrolu kvaliteta:** Prelazak na satnu rezoluciju izvršen je računanjem srednje vrednosti (`mean`) od 12 petominutnih merenja po satu. Da bi satna vrednost bila prihvaćena kao validna, postavljen je uslov da u tom satu mora postojati **najmanje 9 od 12 validnih merenja**. U suprotnom, taj sat je ostavljan kao `NaN`.
* **Obrada satnih rupa u potrošnji:**
  * Kratke rupe do 3 sata popunjavane su linearnom interpolacijom.
  * Duže rupe do 48 sati popunjavane su istorijskim parnjakom — vrednošću iz istog sata prethodne nedelje (`shift(168)`), a ukoliko ona nije dostupna, vrednošću iz istog sata prethodnog dana (`shift(24)`).
  * **Rupe duže od 48 sati:** Kako bi se izbeglo veštačko „izmišljanje“ višednevnih podataka, a istovremeno sačuvao kontinuitet vremenske ose, ove zone su označene posebnom maskom (`long_gap_mask`). Prilikom kreiranja sekvenci (kliznih prozora od 24 sata) za LSTM mrežu, sve sekvence koje dodiruju rupe duže od 48 sati jednostavno su isključene iz treninga, validacije i testiranja.

---

## 3. Čišćenje meteoroloških podataka i spajanje skupova
* **Izbacivanje nepouzdanih kolona (`>30% NaN`):** Sve kolone kojima je nedostajalo više od 30% vrednosti uklonjene su iz skupa kako bi se izbeglo unošenje šuma. Konkretno, kolone `precipprob`, `preciptype` i `severerisk` bile su praktično 100% prazne, dok je kolonama `solarradiation` i `solarenergy` nedostajalo oko 60% podataka.
* **Popunjavanje preostalih nedostajućih vrednosti:**
  * Za kolone padavina i snega (`precip`, `snow`, `snowdepth`), vrednost `NaN` je zamenjena sa `0.0` (odsustvo padavina).
  * Nedostajuće vrednosti udara vetra (`windgust`) popunjene su odgovarajućim vrednostima brzine vetra (`windspeed`).
  * Manji broj preostalih praznih ćelija u numeričkim kolonama (npr. temperatura, vlažnost, pritisak) popunjavan je interpolacijom i istorijskim vrednostima.
* **One-hot encoding za tekstualne vrednosti:** Kolona `conditions` sadrži tekstualne opise vremenskih prilika koje neuronska mreža ne može direktno da obradi. Umesto obične numeracije (1, 2, 3...), koja bi mogla da navede model na pogrešan zaključak da je jedna vremenska pojava „veća“ ili „jača“ od druge, primenjen je *one-hot encoding*. Za svaku kategoriju kreirana je zasebna binarna kolona sa vrednostima `0` ili `1`.
* **Spajanje skupova:** Očišćeni satni podaci o potrošnji i meteorološki podaci spojeni su operacijom **`inner join`** po satnom vremenskom indeksu.

---

## 4. Inženjering obeležja (*Feature Engineering*)

### 4.1. Ciklične kalendarske i meteorološke promenljive
Kalendarske promenljive (sat u danu, dan u nedelji, dan u godini) i pravac vetra (`winddir`) imaju cikličnu prirodu. Kada bi se predstavili običnim brojevima, nastali bi veliki veštački skokovi između kraja i početka ciklusa (npr. između `23:00` i `00:00`, ili između $0^\circ$ i $360^\circ$), što bi zbunjivalo neuronsku mrežu.

Zato su ove veličine transformisane pomoću sinusne i kosinusne funkcije:
$$x_{\sin} = \sin\left(\frac{2\pi x}{T}\right), \quad x_{\cos} = \cos\left(\frac{2\pi x}{T}\right)$$
gde je $T$ period ciklusa (npr. $24$ za sat, $7$ za dan u nedelji, $365$ za dan u godini i $360$ za pravac vetra). Na ovaj način vrednosti su raspoređene na kružnici (slično kao na analognom satu), pa su početak i kraj ciklusa smešteni jedan pored drugog bez veštačkog skoka.

### 4.2. Kalendarski indikatori (`is_weekend`, `is_holiday`)
Dodate su dve binarne (`0/1`) kolone:
* **`is_weekend`:** Označava dane vikenda (subota i nedelja), kada se struktura potrošnje razlikuje od radnih dana.
* **`is_holiday`:** Označava državne praznike u SAD (korišćenjem biblioteke `holidays`), budući da je u analizi podataka uočeno da se tokom praznika obrazac potrošnje značajno menja u odnosu na uobičajene radne dane.

### 4.3. Nelinearan uticaj temperature (`heating_deg`, `cooling_deg`)
Veza između spoljašnje temperature i potrošnje električne energije nije linearna, već ima karakterističan **oblik slova U**:
* U **komfornoj zoni** između $18^\circ\text{C}$ i $22^\circ\text{C}$ potrošnja je najniža jer nema potrebe za grejanjem ni hlađenjem.
* Kada temperatura padne **ispod $18^\circ\text{C}$**, potrošnja raste zbog grejanja.
* Kada temperatura poraste **iznad $22^\circ\text{C}$**, potrošnja raste zbog hlađenja (klima uređaja).

Da bi model lakše i odvojeno naučio osetljivost mreže na zimu i leto, uvedene su dve kolone:
$$\text{heating\_deg} = \max(0,\ 18 - T)$$
$$\text{cooling\_deg} = \max(0,\ T - 22)$$

### 4.4. Lagovi i *rolling* statistika (testna faza vs. finalni 7-dnevni model)
* **Lagovi potrošnje (`lag_1`, `lag_24`, `lag_168`):** Daju modelu kontekst iz prošlosti — potrošnju od pre 1 sat ($t-1$), iz istog sata prethodnog dana ($t-24$) i iz istog sata prethodne nedelje ($t-168$).
* ***Rolling* statistika (`roll_mean_3h`, `roll_max_6h`):** Pokretni prozor računa prosečnu potrošnju u prethodna 3 sata (izravnavanje nasumičnih oscilacija) i maksimalnu potrošnju u prethodnih 6 sati (detekcija skorašnjih špiceva). Korišćen je pomeraj `.shift(1)` kako ciljni sat $t$ koji se predviđa ne bi ušao u proračun.

**Ključna razlika između testne i finalne faze:**
* U **inicijalnom testu za 1 sat unapred** korišćene su sve kolone (`lag_1`, `lag_24`, `lag_168`, `roll_mean_3h`, `roll_max_6h`), čime je postignut MAPE od `0.93%` (naspram `3.14%` za `Naive 1h` model).
* U **finalnom modelu za prognozu 168 sati (7 dana) unapred**, izbačene su sve kolone koje nisu dostupne u trenutku prognoze (`Load_max`, `Load_std`, `lag_1`, `lag_24`, `roll_mean_3h`, `roll_max_6h`). Zadržani su meteorološki podaci, kalendarski indikatori i **`lag_168`** (jedini lag potrošnje koji je za svih 7 budućih dana stvarno poznat iz baze), čime je postignut realan MAPE od **`5.16%`** (više nego duplo bolji od `Naive 168h` modela sa `12.79%`).

---

## 5. Sprečavanje curenja podataka (*Data Leakage*)
Kako bi se obezbedila realna procena kvaliteta modela i sprečilo da model tokom treninga ili testiranja „viri“ u buduće podatke, primenjene su sledeće mere:

1. **Hronološka podela bez mešanja:** Podaci su podeljeni strogo po vremenu u odnosu **80% za trening**, **10% za validaciju** i **10% za testiranje**.
2. **Imputacija bez gledanja u budućnost:** Na validacionom i testnom skupu nedostajuće vrednosti popunjavane su isključivo istorijskim podacima (`shift(168)`, `shift(24)`, `ffill`) i srednjim vrednostima izračunatim na trening skupu.
3. **Izolovana standardizacija (`StandardScaler`):** Prosek i standardna devijacija (`.fit()`) računati su isključivo nad trening podacima (`fit_transform`), dok su na validacioni i testni skup samo primenjene već naučene vrednosti (`transform`). Ciklične (`sin`/`cos`) i binarne (`0/1`) kolone nisu skalirane.
4. **Dostupnost obeležja u trenutku prognoze:** Pri kreiranju *rolling* statistika u testnoj fazi korišćen je pomeraj `.shift(1)`, dok su za finalnu sedmodnevnu prognozu zadržane isključivo promenljive koje su zaista dostupne za svih 168 sati unapred.