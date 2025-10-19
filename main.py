import random
import re
import time
from math import log10

# Implementação baseada no trabalho sobre criptoanálise de cifras de substituição
# Utiliza hill climbing com múltiplas tentativas para quebrar a cifra

class NgramScore:
    # Carrega e processa arquivo de n-gramas para análise de frequência
    def __init__(self, ngram_file, sep=' '):
        self.ngrams = {}
        
        # Lê arquivo e conta n-gramas
        with open(ngram_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    key, count = line.split(sep)
                    self.ngrams[key] = int(count)
        
        # Tamanho do n-grama (ex: 4 para quadgramas)  
        self.L = len(list(self.ngrams.keys())[0])
        self.N = sum(self.ngrams.values())
        
        # Converte contagens para probabilidades logarítmicas
        for key in self.ngrams.keys():
            self.ngrams[key] = log10(float(self.ngrams[key]) / self.N)
        
        # Penalidade para n-gramas não encontrados
        self.floor = log10(0.01 / self.N)
    
    def score(self, text):
        # Calcula score baseado na frequência de n-gramas
        score = 0
        ngrams = self.ngrams.__getitem__
        
        for i in range(len(text) - self.L + 1):
            ngram = text[i:i + self.L]
            if ngram in self.ngrams:
                score += ngrams(ngram)
            else:
                score += self.floor
        
        return score


class SubstitutionCipherBreaker:
    # Implementa algoritmo hill climbing para quebrar cifras de substituição
    
    def __init__(self, fitness_function):
        self.fitness = fitness_function
        self.alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    
    def load_cipher_text(self, filename='encoded.txt'):
        # Lê arquivo binário e converte pra texto
        print(f"Carregando {filename}...")
        
        with open(filename, 'r') as f:
            binary_content = f.read()
        
        # Converte cada palavra binária de 7 bits para ASCII
        binary_words = binary_content.split()
        ascii_text = ""
        
        for bin_str in binary_words:
            if len(bin_str) == 7:
                try:
                    char_value = int(bin_str, 2)
                    ascii_text += chr(char_value)
                except ValueError:
                    pass  # ignora valores inválidos
        
        # Limpa o texto: só letras maiúsculas
        clean_text = re.sub(r'[^A-Z]', '', ascii_text.upper())
        
        print(f"Texto processado: {len(clean_text)} letras.")
        print(f"Primeira parte: {clean_text[:50]}...")
        
        return clean_text
    
    def decrypt(self, cipher_text, key):
        # Aplica substituição usando a chave
        translation_map = str.maketrans(key, self.alphabet)
        return cipher_text.translate(translation_map)
    
    def optimize_key(self, cipher_text, attempt_id=0):
        # Uma tentativa de hill climbing 
        print(f"[Tentativa {attempt_id}] Começando...")
        
        # Gera chave aleatória inicial
        alphabet_list = list(self.alphabet)
        random.shuffle(alphabet_list)
        current_key = "".join(alphabet_list)
        
        # Avalia chave inicial
        decrypted_text = self.decrypt(cipher_text, current_key)
        current_score = self.fitness.score(decrypted_text)
        
        # Parâmetros do algoritmo
        no_improvement = 0
        max_no_improvement = 1500  # para quando parar de tentar
        max_iterations = 20000
        
        for iteration in range(max_iterations):
            # Cria nova chave trocando duas letras
            new_key = list(current_key)
            i, j = random.sample(range(26), 2)
            new_key[i], new_key[j] = new_key[j], new_key[i]
            new_key = "".join(new_key)
            
            # Testa nova chave
            new_decrypted = self.decrypt(cipher_text, new_key)
            new_score = self.fitness.score(new_decrypted)
            
            # Se melhorou, aceita
            if new_score > current_score:
                current_score = new_score
                current_key = new_key
                no_improvement = 0
            else:
                no_improvement += 1
            
            # Log a cada 1000 iterações
            if iteration % 1000 == 0 and iteration > 0:
                print(f"[Tentativa {attempt_id}] {iteration} iterações... Score: {current_score:.1f}")
            
            # Para se não melhorou por muito tempo
            if no_improvement > max_no_improvement:
                print(f"[Tentativa {attempt_id}] Parou após {iteration} iterações (sem melhoria)")
                break
        
        if iteration == max_iterations - 1:
            print(f"[Tentativa {attempt_id}] Atingiu limite máximo de iterações")
        
        final_text = self.decrypt(cipher_text, current_key)
        return current_key, current_score, final_text
    
    def break_cipher(self, cipher_text, num_attempts=10):
        # Roda várias tentativas para achar o melhor resultado
        print(f"\n=== Tentando quebrar a cifra com {num_attempts} tentativas ===")
        
        best_key = ""
        best_score = -999999  # começa com score muito ruim
        best_text = ""
        
        for i in range(num_attempts):
            key, score, text = self.optimize_key(cipher_text, i + 1)
            
            print(f"Tentativa {i + 1}: Score = {score:.1f}")
            
            if score > best_score:
                print(f">>> Novo melhor resultado! (Score: {score:.1f})")
                best_score = score
                best_key = key
                best_text = text
            
            print("-" * 40)
        
        return best_key, best_score, best_text


# Função para formatar o texto de saída
def add_spaces(text, chunk_size=5):
    # Adiciona espaços a cada N letras para facilitar leitura
    return ' '.join([text[i:i+chunk_size] for i in range(0, len(text), chunk_size)])


def main():
    # Programa principal
    start = time.time()
    
    # Carrega a métrica de n-gramas
    fitness = NgramScore('quadgrams.txt')
    print("Carregou quadgramas OK")
    
    # Inicializa o quebrador
    breaker = SubstitutionCipherBreaker(fitness)
    
    # Carrega o texto cifrado
    cipher_text = breaker.load_cipher_text('encoded.txt')
    if not cipher_text:
        print("Erro ao carregar arquivo!")
        return
    
    # Tenta quebrar a cifra
    best_key, best_score, decrypted = breaker.break_cipher(cipher_text, 10)
    
    # Mostra os resultados
    elapsed = time.time() - start
    print(f"\n=== RESULTADO FINAL ===")
    print(f"Tempo: {elapsed:.1f} segundos")
    print(f"Chave encontrada: {best_key}")
    print(f"Score final: {best_score:.1f}")
    print(f"\nTexto decodificado:")
    print(decrypted)
    print(f"\nCom espaços: {add_spaces(decrypted)}")
    
    # Mostra o mapeamento das letras
    print(f"\nMapeamento da chave:")
    for i in range(26):
        orig = chr(ord('A') + i)
        mapped = best_key[i]
        print(f"{orig}->{mapped}", end="  ")
        if (i + 1) % 8 == 0:
            print()  # quebra linha a cada 8


if __name__ == "__main__":
    main()