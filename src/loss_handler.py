from common import PRIO_HIGH

class LossHandler:
    def __init__(self, max_retx=2):
        self.max_retx = max_retx
        self.retx_count = {}  # seq -> count

    def should_retransmit(self, seq, priority):
        if priority != PRIO_HIGH:
            return False
        c = self.retx_count.get(seq, 0)
        if c < self.max_retx:
            self.retx_count[seq] = c + 1
            return True
        return False

    def clear(self, seq):
        self.retx_count.pop(seq, None)
