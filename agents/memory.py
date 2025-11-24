class Memory:
    def __init__(self):
        self.db = {}

    def store(self, query, result):
        self.db[query] = result

    def get(self, query):
        return self.db.get(query, None)
