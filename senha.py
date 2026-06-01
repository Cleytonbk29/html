import random
import string

def gerar_senha(tamanho=8):
    caracteres = string.ascii_letters + string.digits
    senha = ''.join(random.choice(caracteres) for _ in range(tamanho))
    return senha

# Execução
tamanho = int(input("Digite o tamanho da senha: "))
print("Senha gerada:", gerar_senha(tamanho))

