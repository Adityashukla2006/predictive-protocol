class EmaDelayPredictor:
    def __init__(self, alpha = 0.2):
        self.alpha = alpha
        self.estimate = None

    def update(self,sample_ms : float):
        if self.estimate is None:
            self.estimate = sample_ms
        else:
            self.estimate = self.alpha * sample_ms + (1 - self.alpha) * self.estimate
    
    def get(self):
        return self.estimate or 0.0 