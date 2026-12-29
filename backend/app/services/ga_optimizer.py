import random
from typing import Any, Callable

import numpy as np
from tensorflow.keras import backend as K
from tensorflow.keras.callbacks import EarlyStopping

SEARCH_SPACE: dict[str, list[Any]] = {
    "num_layers": [1, 2],
    "units": [32, 64, 96, 128],
    "dropout": [0.1, 0.2, 0.3],
    "learning_rate": [5e-4, 1e-3, 2e-3],
    "batch_size": [32, 64, 128],
}


class GeneticHyperparamOptimizer:
    def __init__(
        self,
        build_model_fn: Callable[[dict[str, Any], tuple[int, int]], Any],
        population_size: int = 6,
        generations: int = 4,
        mutation_rate: float = 0.25,
        ga_epochs: int = 12,
        ga_patience: int = 3,
        seed: int = 42,
    ) -> None:
        self.build_model_fn = build_model_fn
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.ga_epochs = ga_epochs
        self.ga_patience = ga_patience
        self.rng = random.Random(seed)

    def optimize(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        base_params: dict[str, Any],
    ) -> tuple[dict[str, Any], float]:
        input_shape = (X_train.shape[1], X_train.shape[2])
        population = [self._random_individual() for _ in range(self.population_size)]

        best_ind: dict[str, Any] = population[0]
        best_loss = float("inf")

        for gen in range(self.generations):
            scored: list[tuple[float, dict[str, Any]]] = []
            for idx, ind in enumerate(population):
                loss = self._evaluate(ind, input_shape, X_train, y_train, X_val, y_val)
                scored.append((loss, ind))
                print(
                    f"[GA gen {gen + 1}/{self.generations} | jedinka {idx + 1}/{self.population_size}] "
                    f"val_loss={loss:.5f} | params={ind}"
                )

            scored.sort(key=lambda x: x[0])
            if scored[0][0] < best_loss:
                best_loss, best_ind = scored[0][0], scored[0][1].copy()

            
            next_population = [scored[0][1].copy()]
            while len(next_population) < self.population_size:
                p1 = self._tournament_select(scored)
                p2 = self._tournament_select(scored)
                child = self._crossover(p1, p2)
                child = self._mutate(child)
                next_population.append(child)

            population = next_population

        merged_params = {**base_params, **best_ind}
        return merged_params, best_loss

    def _evaluate(
        self,
        ind: dict[str, Any],
        input_shape: tuple[int, int],
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
    ) -> float:
        K.clear_session()
        model = self.build_model_fn(ind, input_shape)
        es = EarlyStopping(
            monitor="val_loss",
            patience=self.ga_patience,
            restore_best_weights=True,
        )
        history = model.fit(
            X_train,
            y_train,
            validation_data=(X_val, y_val),
            epochs=self.ga_epochs,
            batch_size=int(ind["batch_size"]),
            callbacks=[es],
            verbose=0,
        )
        return float(min(history.history["val_loss"]))

    def _random_individual(self) -> dict[str, Any]:
        return {k: self.rng.choice(v) for k, v in SEARCH_SPACE.items()}

    def _tournament_select(self, scored: list[tuple[float, dict[str, Any]]], k: int = 2) -> dict[str, Any]:
        candidates = self.rng.sample(scored, k=min(k, len(scored)))
        candidates.sort(key=lambda x: x[0])
        return candidates[0][1]

    def _crossover(self, p1: dict[str, Any], p2: dict[str, Any]) -> dict[str, Any]:
        return {k: self.rng.choice([p1[k], p2[k]]) for k in SEARCH_SPACE}

    def _mutate(self, ind: dict[str, Any]) -> dict[str, Any]:
        mutated = ind.copy()
        for k, values in SEARCH_SPACE.items():
            if self.rng.random() < self.mutation_rate:
                mutated[k] = self.rng.choice(values)
        return mutated