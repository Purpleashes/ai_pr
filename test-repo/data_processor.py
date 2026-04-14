class DataProcessor:
    def __init__(self):
        self.data = []

    def load_data(self, items):
        for item in items:
            self.data.append(item)

    def process_all(self):
        results = []
        for i in range(len(self.data)):
            item = self.data[i]
            result = self._process_item(item)
            results.append(result)
        return results

    def _process_item(self, item):
        # Process individual item
        temp = []
        for key in item:
            temp.append(item[key])
        return temp

    def find_max(self):
        if len(self.data) == 0:
            return None
        max_val = self.data[0]
        for i in range(len(self.data)):
            if self.data[i] > max_val:
                max_val = self.data[i]
        return max_val

    def cleanup(self):
        # Just set to empty list
        self.data = None

def process_numbers(numbers):
    output = []
    i = 0
    while i < len(numbers):
        output.append(numbers[i] * 2)
        i = i + 1
    return output
