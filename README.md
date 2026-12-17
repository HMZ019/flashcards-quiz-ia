# Flashcards e Quiz com IA

Gera flashcards e questões de múltipla escolha a partir de um texto ou PDF, usando o Gemini. A resposta da IA vem em JSON, é validada com Pydantic e pode ser exportada em JSON e CSV.

![Flashcards na tela do app, com um cartão virado](print.png)

Na tela, os flashcards viram ao clicar, o quiz mostra o placar de acertos e os arquivos ficam na aba "Baixar".

## O que faz

- Recebe texto colado, arquivo `.txt` ou PDF
- Pede a resposta no formato de um schema e valida o que chega
- Recusa índice fora de 0 a 3, alternativas repetidas e textos vazios
- Se a resposta vier errada, envia o erro de volta à IA (até 2 novas tentativas)
- Embaralha as alternativas no código
- Exporta `deck.json`, `flashcards.csv` e `quiz.csv`

## Tecnologias

Python, google-genai, Pydantic, pypdf, python-dotenv e Streamlit.

## Como rodar (Windows, PowerShell)

Precisa de Python 3.11 ou mais novo (testado no 3.14) e de uma chave grátis do [Google AI Studio](https://aistudio.google.com/apikey).

```powershell
git clone https://github.com/HMZ019/flashcards-quiz-ia.git
cd flashcards-quiz-ia
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
notepad .env
```

No `.env`, preencha:

```
GEMINI_API_KEY=sua_chave
GEMINI_MODEL=gemini-3.5-flash-lite
```

Tela no navegador:

```powershell
.\.venv\Scripts\python -m streamlit run app.py
```

Terminal (salva os arquivos na pasta `saida/`):

```powershell
.\.venv\Scripts\python gerador.py exemplo.txt -n 3
```

Use `--ver-texto` para conferir o que foi lido antes de enviar à API.

Testes (não usam a API):

```powershell
.\.venv\Scripts\python -m unittest
```

## Limitações

- **A IA pode errar.** A validação confere o formato, não se a resposta está certa. Revise antes de estudar.
- **Não envie dados pessoais:** no plano gratuito do Gemini, o conteúdo pode ser usado pelo Google.
- Usa no máximo os primeiros 20.000 caracteres do texto.
- Gera de 1 a 5 flashcards e questões por vez.
- PDF escaneado (só imagem) não funciona, e em PDF com colunas ou tabelas o texto pode sair fora de ordem.
- O Gemini pode responder erro 503 quando está com muita demanda. Tente de novo mais tarde.

## O que aprendi

- JSON válido não significa conteúdo correto: a saída da IA precisa ser tratada como não confiável.
- Com Pydantic, o mesmo schema serve para pedir o formato e para conferir a resposta.
- Testar com um cliente falso permite validar o código sem gastar a cota da API.
- Uma variável de ambiente antiga no Windows pode ter prioridade sobre o `.env` e causar erro 401.
- Chaves ficam só no `.env`, que está no `.gitignore`.
