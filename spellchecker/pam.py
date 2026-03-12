# spellchecker/pam.py
import random
from .distance import levenshtein_distance

class PAM:
    def __init__(self, data, k=3, max_iter=10):
        self.data = data
        self.k = min(k, len(data))
        self.max_iter = max_iter

    def fit(self):
        self.medoids = random.sample(self.data, self.k)
        for _ in range(self.max_iter):
            clusters = {m: [] for m in self.medoids}
            for word in self.data:
                closest_medoid = min(self.medoids, key=lambda m: levenshtein_distance(word, m))
                clusters[closest_medoid].append(word)
            new_medoids = []
            for medoid, words in clusters.items():
                best_medoid = medoid
                best_cost = self.total_cost(words, medoid)
                for candidate in words:
                    cost = self.total_cost(words, candidate)
                    if cost < best_cost:
                        best_cost = cost
                        best_medoid = candidate
                new_medoids.append(best_medoid)
            if set(new_medoids) == set(self.medoids):
                break
            self.medoids = new_medoids
        self.clusters = clusters
        return clusters

    def total_cost(self, words, medoid):
        return sum(levenshtein_distance(word, medoid) for word in words)