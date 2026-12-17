import { useState } from 'react'
import { baixar, mensagemDeErro } from '../api'
import type { Deck } from '../tipos'

const ARQUIVOS = [
  { nome: 'deck.json', descricao: 'Tudo em JSON, para usar em outros programas.' },
  { nome: 'flashcards.csv', descricao: 'Cartões em planilha (abre no Excel).' },
  { nome: 'quiz.csv', descricao: 'Questões com a letra correta, em planilha.' },
]

export function Baixar({ deck }: { deck: Deck }) {
  const [erro, setErro] = useState('')

  async function pegar(nome: string) {
    setErro('')
    try {
      await baixar(deck, nome)
    } catch (falha) {
      setErro(mensagemDeErro(falha))
    }
  }

  return (
    <div className="baixar">
      {ARQUIVOS.map(({ nome, descricao }) => (
        <div key={nome} className="item-baixar">
          <div>
            <p className="nome-arquivo">{nome}</p>
            <p className="suave">{descricao}</p>
          </div>
          <button type="button" className="botao-escuro" onClick={() => pegar(nome)}>
            Baixar
          </button>
        </div>
      ))}
      {erro && (
        <p className="texto-vermelho" role="alert">
          {erro}
        </p>
      )}
    </div>
  )
}
