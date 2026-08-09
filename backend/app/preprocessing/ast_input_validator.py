import numpy as np


class ASTInputValidator:

    def __init__(self, expected_sample_rate=16000):
        self.expected_sample_rate = expected_sample_rate

    def validate_audio(self, audio, sample_rate):
        errors = []

        if audio is None:
            errors.append("Audio data is empty.")

        if sample_rate != self.expected_sample_rate:
            errors.append(
                f"Expected sample rate {self.expected_sample_rate} Hz, "
                f"got {sample_rate} Hz."
            )

        if isinstance(audio, np.ndarray):
            if audio.size == 0:
                errors.append("Audio contains no samples.")

            if not np.isfinite(audio).all():
                errors.append("Audio contains invalid values.")

        if errors:
            return {
                "valid": False,
                "errors": errors
            }

        return {
            "valid": True,
            "errors": []
        }
