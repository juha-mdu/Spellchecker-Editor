# spellchecker/spellchecker.py
import heapq
from .pam import PAM
from .distance import levenshtein_distance

class SpellChecker:
    def __init__(self, lexicon, k=50):  # Increase k for large lexicons
        """
        lexicon: list of words
        k: number of PAM clusters (medoids)
        """
        self.lexicon = set(lexicon)
        self.pam = PAM(list(self.lexicon), k=k)
        self.clusters = self.pam.fit()
        self.medoids = self.pam.medoids

        # ---------- Distance cache for speed ----------
        self.distance_cache = {}

    # ---------- Cached Levenshtein distance ----------
    def cached_distance(self, w1, w2):
        key = tuple(sorted([w1, w2]))
        if key not in self.distance_cache:
            self.distance_cache[key] = levenshtein_distance(w1, w2)
        return self.distance_cache[key]

    # ---------- Check if a word exists ----------
    def check(self, word):
        return word in self.lexicon

    # ---------- Suggest words ----------
    def suggest(self, word, max_suggestions=5):
        word = word.lower()

        # Step 1: prefix matches
        prefix_matches = [w for w in self.lexicon if w.startswith(word)]
        if prefix_matches:
            return prefix_matches[:max_suggestions]

        # Step 2: find 2 closest medoids (using cached distance)
        closest_medoids = sorted(self.medoids, key=lambda m: self.cached_distance(word, m))[:2]
        
        # Step 3: collect candidate words with prefix filtering
        candidates = []
        for medoid in closest_medoids:
            # Only include words starting with the same first letter
            filtered = [w for w in self.clusters[medoid] if w.startswith(word[0])]
            if filtered:
                candidates.extend(filtered)
            else:
                candidates.extend(self.clusters[medoid])

         # Safety fallback
        if not candidates:
            candidates = list(self.lexicon)
        # Step 4: rank candidates by Levenshtein distance (using cache)
        distances = [(self.cached_distance(word, w), w) for w in candidates]
        best = heapq.nsmallest(max_suggestions, distances)
        return [w for d, w in best]