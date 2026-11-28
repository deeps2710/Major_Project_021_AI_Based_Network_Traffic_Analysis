"""CPU fully connected reconstruction network using the existing scikit-learn stack."""

from copy import deepcopy
from time import perf_counter

import joblib
import numpy as np
from sklearn.neural_network import MLPRegressor


def reconstruction_error(model, values, batch_size=4096):
    scores = np.empty(len(values), dtype=np.float64)
    for start in range(0, len(values), batch_size):
        batch = values[start:start + batch_size]
        reconstructed = model.predict(batch)
        scores[start:start + len(batch)] = np.mean(np.square(batch - reconstructed), axis=1)
    if not np.isfinite(scores).all():
        raise ValueError("Nonfinite reconstruction error")
    return scores


def train_autoencoder(train_benign, validation_benign, checkpoint_path, signature, log,
                      max_epochs=20, patience=3, min_delta=1e-5):
    """External benign validation drives early stopping, never sklearn's random holdout."""
    rng = np.random.default_rng(42)
    model = MLPRegressor(hidden_layer_sizes=(64, 32, 16, 32, 64), activation="relu",
                         solver="adam", alpha=1e-4, batch_size=256, learning_rate_init=.001,
                         max_iter=1, shuffle=False, random_state=42, early_stopping=False)
    best_model, best_loss, best_epoch, stale, elapsed = None, float("inf"), 0, 0, 0.0
    history = []
    if checkpoint_path.exists():
        state = joblib.load(checkpoint_path)
        if state["signature"] != signature:
            raise ValueError("Autoencoder checkpoint differs from current protocol; preserve it and use a new run")
        model, best_model, best_loss, best_epoch, stale, elapsed, history = (
            state[k] for k in ("model", "best_model", "best_loss", "best_epoch", "stale", "elapsed", "history"))
        rng.bit_generator.state = state["rng_state"]
        log(f"Resuming Autoencoder after epoch {len(history)}")
    started = perf_counter()
    for epoch in range(len(history) + 1, max_epochs + 1):
        if stale >= patience:
            break
        tick = perf_counter()
        permutation = rng.permutation(len(train_benign))
        batch_ordered = train_benign[permutation]
        # partial_fit performs one epoch, retaining Adam optimizer state.
        model.partial_fit(batch_ordered, batch_ordered)
        train_mse = float(reconstruction_error(model, train_benign).mean())
        validation_mse = float(reconstruction_error(model, validation_benign).mean())
        if validation_mse < best_loss - min_delta:
            best_model, best_loss, best_epoch, stale = deepcopy(model), validation_mse, epoch, 0
        else:
            stale += 1
        history.append({"epoch": epoch, "training_mse": train_mse,
                        "benign_validation_mse": validation_mse,
                        "epoch_seconds": perf_counter() - tick, "is_best_so_far": best_epoch == epoch})
        state = dict(signature=signature, model=model, best_model=best_model, best_loss=best_loss,
                     best_epoch=best_epoch, stale=stale, elapsed=elapsed + perf_counter() - started,
                     history=history, rng_state=rng.bit_generator.state)
        joblib.dump(state, checkpoint_path, compress=3)
        log(f"Epoch {epoch:02d}/{max_epochs}: train MSE={train_mse:.8g}; benign validation MSE={validation_mse:.8g}; best={best_epoch}")
    if best_model is None:
        raise RuntimeError("Autoencoder did not produce a valid trained checkpoint")
    return best_model, {
        "training_time_seconds": elapsed + perf_counter() - started,
        "epochs_completed": len(history), "best_epoch": best_epoch,
        "best_benign_validation_mse": best_loss, "history": history,
        "early_stopping_validation_records": len(validation_benign),
    }
