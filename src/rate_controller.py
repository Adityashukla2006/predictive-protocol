class RateController:
    def __init__(self, min_interval=0.005, max_interval=0.1, start_interval=0.02):
        self.min_i = min_interval
        self.max_i = max_interval
        self.interval = start_interval
        self.prev_est = None

    def on_feedback(self, est_delay_ms: float, loss_recent: float):
        # AIMD-ish:
        # If delay rising or loss > 0, back off additively,
        # else, decrease interval multiplicatively.
        rising = False
        if self.prev_est is not None and est_delay_ms > self.prev_est * 1.10:
            rising = True
        self.prev_est = est_delay_ms

        if loss_recent > 0.02 or rising:
            self.interval = min(self.max_i, self.interval + 0.005)
        else:
            self.interval = max(self.min_i, self.interval * 0.95)
        return self.interval

    def get_interval(self):
        return self.interval
