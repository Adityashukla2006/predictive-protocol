from collections import deque

class PriorityQueue:
    def __init__(self):
        self.high = deque()
        self.low = deque()

    def push(self,item,priority:int):
        if priority == 0:
            self.high.append(item)
        else:
            self.low.append(item)
    
    def pop(self):
        if self.high:
            return self.high.popleft()
        elif self.low:
            return self.low.popleft()
        else:
            raise IndexError("pop from an empty priority queue")
    
    def __len__(self):
        return len(self.high) + len(self.low)