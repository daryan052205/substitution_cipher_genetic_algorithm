
import random 
import math
from alive_progress import alive_bar
import json
import matplotlib.pyplot as plt


alphabet = "abcdefghijklmnopqrstuvwxyz"
frequencyorder="etaoinshrdlcumwfgypbvkjxqz"

def frequency(letter, text):
    filtered = list(filter(lambda c: c.isalpha(), text.lower()))
    count = filtered.count(letter)
    return count / len(filtered) if filtered else 0

def is_valid_key(key) -> bool:
    return set(key) == set(alphabet)

def keygenerator(text,langage='en')->str:#after some reasearch igt seems that this method might not work 
    """ To be efficient instead a generating a random first key , here we will be generating a using based on the frequency of letter for each langage"""
    temp=[]
    for i in alphabet:
        p=frequency(i,text)
        temp.append((i,p))
    temp.sort(key=lambda x: x[1], reverse=True)
    key = "".join([letter for letter, p in temp])
    return key 


def frequency_key(text):
    cipher_sorted = keygenerator(text)
    mapping = {}
    for i, c in enumerate(cipher_sorted):
        mapping[c] = frequencyorder[i]

    key = [mapping[c] for c in alphabet]
    if is_valid_key(key):return key




def random_key():
    letters = list(alphabet)
    random.shuffle(letters)
    if is_valid_key(letters):
        return letters

def decode(ciphertext: str, key: list[str]) -> str:
    decoded = []
    mapping = {key[i]: frequencyorder[i] for i in range(26)}
    for letter in ciphertext:
        if 'a' <= letter <= 'z':
            decoded.append(mapping[letter])
        else:
            decoded.append(letter)
    return "".join(decoded)




def fitness(decoded, bigram_probs, trigram_probs, words_set, word_weight=0.2, sample_size=50):
    """
    Compute fitness of decoded text.
    - Uses log-probability of bigrams and trigrams.
    - Adds word existence bonus with limited sampling.
    
    Args:
        decoded (str): decoded text candidate
        bigram_probs (dict): bigram probabilities
        trigram_probs (dict): trigram probabilities
        words_set (set): set of valid words (fast O(1) lookup)
        word_weight (float): weight to apply to dictionary bonus
        sample_size (int): how many words to check max
    
    Returns:
        float: fitness score
    """
    # ---------- 1. N-gram scoring ----------
    score = 0.0

    # bigrams
    for i in range(len(decoded) - 1):
        bg = decoded[i:i+2]
        score += math.log(bigram_probs.get(bg, 1e-9))  # smoothing

    # trigrams
    for i in range(len(decoded) - 2):
        tg = decoded[i:i+3]
        score += math.log(trigram_probs.get(tg, 1e-9))

    # ---------- 2. Word existence bonus ----------
    words = decoded.split()
    
    if len(words) > sample_size:
        # random sample to avoid O(N) complexity
        words = random.sample(words, sample_size)

    word_hits = sum(1 for w in words if w in words_set)
    score += word_weight * (word_hits / len(words))  # normalized
    
    return score

def crossover(parent1, parent2):
    size = len(parent1)
    child = [None] * size

    # 1. Pick random slice
    start, end = sorted(random.sample(range(size), 2))

    # 2. Copy slice from parent1
    child[start:end+1] = parent1[start:end+1]

    # 3. Fill remaining positions from parent2
    pointer = 0
    for i in range(size):
        if child[i] is None:
            while parent2[pointer] in child:
                pointer += 1
            child[i] = parent2[pointer]

    return child
def word_match_score(decoded_text, word_list):
    """
    Returns the fraction of words in decoded_text that exist in word_list.
    """
    words = decoded_text.lower().split()
    if not words:
        return 0
    matches = sum(1 for w in words if w in word_list)
    return matches / len(words)

    
def mutate(key, mutation_rate=0.05):
    key = key.copy()
    for i in range(len(key)):
        if random.random() < mutation_rate:
            j = random.randint(0, len(key)-1)
            key[i], key[j] = key[j], key[i]
    return key
def next_generation(selected_population, population_size=100, mutation_rate=0.05):
    new_population = []

    # Elitism: keep best key
    new_population.append(selected_population[0])

    while len(new_population) < population_size:
        # Pick two parents randomly
        parent1, parent2 = random.sample(selected_population, 2)

        # Crossover
        child = crossover(parent1, parent2)

        # Mutation
        child = mutate(child, mutation_rate)

        new_population.append(child)

    return new_population


def init_population(ciphertext:str,populationsize:int):
    population=[]
    for i in range(populationsize):
        if i==populationsize//2:population.append(frequency_key(ciphertext))
        else:population.append(random_key())
    return population


def genetic_algorithm(ciphertext, bigram_probs, trigram_probs, words_set,
                      population_size=100, generations=200, mutation_rate=0.05, top_frac=0.2):

    population = init_population(ciphertext, population_size)

    best_key = None
    best_score = -math.inf
    history = []  # keep track of scores for visualization
    with alive_bar(generations, title="Running Genetic Algorithm") as bar:
        for gen in range(generations):
            fitness_scores = {}

            # Evaluate fitness
            for key in population:
                decoded = decode(ciphertext.strip(), key)
                total_score = fitness(decoded, bigram_probs, trigram_probs, words_set)
                fitness_scores[tuple(key)] = total_score

                # Track best key
                if total_score > best_score:
                    best_score = total_score
                    best_key = key

            # Selection
            sorted_keys = sorted(fitness_scores.items(), key=lambda x: x[1], reverse=True)
            num_selected = max(2, int(len(sorted_keys) * top_frac))
            selected_population = [list(key) for key, score in sorted_keys[:num_selected]]

            # Store best score for visualization
            history.append(best_score)

            # Print progress
            
            #Generate next generation
            population = next_generation(selected_population, population_size, mutation_rate)
            bar()

    return best_key, history

def plot_history(history):
    plt.figure(figsize=(10,6))
    plt.plot(history, marker='o', linestyle='-', color='b')
    plt.title("Genetic Algorithm Fitness Evolution")
    plt.xlabel("Generation")
    plt.ylabel("Best Fitness Score")
    plt.grid(True, alpha=0.3)
    plt.show()

def choose():
    options = {
        0: "Interrupt",
        1: "Decrypt a text",
        2: "Soon..."
    }

    while True:
        print("\nMenu:")
        for k, v in options.items():
            print(f"{k} - {v}")
        try:
            option = int(input("Choose an option: "))
            if option in options:
                return option
            else:
                print("Please enter a valid option.")
        except ValueError:
            print("Invalid input, please enter a number.")


def main():
    while True:
        choice = choose()
        if choice == 0:
            print("Exiting program...")
            break
        elif choice == 1:
            ciphertextlink=input('full path to your file :')
            with open("bigramsprobs.json", "r") as f:
                bigram_probs = json.load(f)
            with open("trigramsprobs.json", "r") as f:
                trigram_probs = json.load(f)
            
            f=open('./words.txt','r')
            word_list=f.readlines()
            f.close()
            word_list=[i.strip() for i in word_list]
            words_set = set(word_list) 
            with open(ciphertextlink,'r',encoding='utf-8') as f:
                ciphertext=f.read()
            print(" Starting decryption...")
            
            best_key=genetic_algorithm(ciphertext,bigram_probs,trigram_probs,words_set)
            print(decode(ciphertext, best_key[0]))
        elif choice == 2:
            print("🚧 Feature coming soon!")

main()