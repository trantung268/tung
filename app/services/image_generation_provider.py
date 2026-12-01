from abc import ABC, abstractmethod

class ImageGenerationProvider(ABC):
    """Extension point only; no AI provider is included in Phase 1."""
    @abstractmethod
    def generate(self, reference_image):
        raise NotImplementedError
