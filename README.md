# Flashcards e Quiz com IA

Cole um texto ou envie um PDF: o Gemini monta flashcards e um quiz, a resposta é validada com Pydantic e você estuda um cartão por vez, marcando o que já sabe.

![Mesa de foco: um cartão por vez, com placar do que já sei](print.png)

## O que faz

- **Mesa de foco:** um cartão por vez. "Já sei" tira da pilha; "Revisar de novo" manda para o fim. Atalhos: `Espaço`, `1` e `2`.
- **Quiz** com placar, explicação de cada resposta e "Refazer só as que errei".
- **Exportar** em JSON e CSV (abre no Excel).
- **Exemplo pronto** para testar sem chave.
- **Chave do próprio visitante:** fica só na aba do navegador e não é guardada no servidor.

## Como funciona

1. A tela (React) envia o texto ou o arquivo para a API (FastAPI), com a chave do visitante num cabeçalho.
2. A API pede ao Gemini a resposta no formato do schema `Deck` (`model_json_schema()`) e valida com `model_validate_json`.
3. Regras extras: exatamente 4 alternativas, índice de 0 a 3, sem alternativas repetidas, quantidade pedida.
4. Se a resposta vier errada, o erro de validação volta para a IA (até 2 novas tentativas).
5. Se o modelo estiver sobrecarregado, tenta um segundo modelo.
6. As alternativas são embaralhadas no código, porque a IA tende a pôr a certa sempre no mesmo lugar.

## Tecnologias

- **Tela:** React 19, TypeScript e Vite
- **API:** Python, FastAPI, Pydantic, google-genai e pypdf
- **Deploy:** Vercel

## Como rodar

Precisa de Python 3.12 ou mais novo, Node.js e uma chave grátis do [Google AI Studio](https://aistudio.google.com/apikey).

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
cd web
npm install
npm run build
cd ..
.\.venv\Scripts\python -m uvicorn main:app --port 8000
```

Abra http://localhost:8000 e cole sua chave na tela.

Para mexer na tela com recarga automática, deixe a API rodando e, em outro terminal:

```powershell
cd web
npm run dev
```

Testes (não usam a API do Gemini):

```powershell
.\.venv\Scripts\python -m unittest
```

Também dá para gerar pelo terminal, usando a chave do `.env`:

```powershell
.\.venv\Scripts\python gerador.py exemplo.txt -n 3
```

## Limitações

- **A IA pode errar.** A validação confere o formato, não se a resposta está certa.
- **Não envie dados pessoais:** no plano grátis do Gemini, o Google pode usar o conteúdo.
- Usa no máximo 20.000 caracteres por vez e gera de 1 a 5 cartões e questões.
- Arquivo de até 4 MB. PDF escaneado (só imagem) não funciona.
- Uma geração leva de 20 a 60 segundos.
- O progresso não é salvo entre visitas.

## O que aprendi

- JSON válido não significa conteúdo correto: a saída da IA precisa ser tratada como não confiável.
- Com Pydantic, o mesmo schema serve para pedir o formato e para conferir a resposta.
- Testar com um cliente falso valida o código sem gastar a cota da API.
- Como receber a chave do usuário sem guardá-la e sem repassar erros que possam expô-la.
- Separar a lógica (Python) da tela permitiu trocar Streamlit por React sem reescrever a geração.

A primeira versão, com tela em Streamlit, está em [flashcards-quiz-ia-streamlit](https://github.com/HMZ019/flashcards-quiz-ia-streamlit).
