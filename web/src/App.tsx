import { useEffect, useRef, useState } from 'react'
import { Baixar } from './componentes/Baixar'
import { Entrada } from './componentes/Entrada'
import { MesaDeFoco } from './componentes/MesaDeFoco'
import { PainelChave } from './componentes/PainelChave'
import { Quiz } from './componentes/Quiz'
import { DECK_EXEMPLO } from './exemplo'
import type { Deck } from './tipos'

const CHAVE_SESSAO = 'chave-gemini'
const ABAS = [
  { id: 'cartoes', nome: 'Cartões' },
  { id: 'quiz', nome: 'Quiz' },
  { id: 'baixar', nome: 'Baixar' },
] as const
type Aba = (typeof ABAS)[number]['id']

export default function App() {
  // sessionStorage: a chave some quando a aba é fechada
  const [chave, setChave] = useState(() => sessionStorage.getItem(CHAVE_SESSAO) ?? '')
  const [deck, setDeck] = useState<Deck | null>(null)
  const [exemplo, setExemplo] = useState(false)
  const [aviso, setAviso] = useState<string | null>(null)
  const [rodada, setRodada] = useState(0)
  const [aba, setAba] = useState<Aba>('cartoes')
  const estudo = useRef<HTMLElement>(null)

  useEffect(() => {
    if (chave) sessionStorage.setItem(CHAVE_SESSAO, chave)
    else sessionStorage.removeItem(CHAVE_SESSAO)
  }, [chave])

  useEffect(() => {
    if (rodada === 0) return
    // o foco sai do botão clicado: assim o Espaço vira o cartão, em vez de clicar de novo
    estudo.current?.focus({ preventScroll: true })
    estudo.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [rodada])

  function mostrar(novo: Deck, novoAviso: string | null, ehExemplo: boolean) {
    setDeck(novo)
    setAviso(novoAviso)
    setExemplo(ehExemplo)
    setAba('cartoes')
    setRodada((r) => r + 1)
  }

  return (
    <>
      <header className="cabecalho">
        <p className="marca">Flashcards e Quiz com IA</p>
        <h1>Estude um cartão por vez.</h1>
        <p className="subtitulo">
          Cole um texto ou envie um PDF. A IA monta os cartões e o quiz; você decide o que já sabe.
        </p>
        <button
          type="button"
          className="botao-principal topo-exemplo"
          onClick={() => mostrar(DECK_EXEMPLO, null, true)}
        >
          Ver um exemplo sem chave
        </button>
      </header>

      <main>
        <div className="coluna">
          <PainelChave chave={chave} aoMudar={setChave} />
          <Entrada
            chave={chave}
            aoGerar={(novo, novoAviso) => mostrar(novo, novoAviso, false)}
            aoVerExemplo={() => mostrar(DECK_EXEMPLO, null, true)}
          />
        </div>

        {deck && (
          <section className="estudo" ref={estudo} aria-label="Estudo" tabIndex={-1}>
            <p className="faixa">
              {exemplo
                ? 'Exemplo pronto sobre fotossíntese. Coloque sua chave para gerar com o seu texto.'
                : 'A IA pode errar: confira as respostas antes de confiar nelas.'}
              {aviso && ` ${aviso}`}
            </p>

            <div className="abas" role="tablist" aria-label="Modo de estudo">
              {ABAS.map(({ id, nome }) => (
                <button
                  key={id}
                  type="button"
                  role="tab"
                  id={`aba-${id}`}
                  aria-selected={aba === id}
                  aria-controls={`painel-${id}`}
                  onClick={() => setAba(id)}
                >
                  {nome}
                </button>
              ))}
            </div>

            <div role="tabpanel" id={`painel-${aba}`} aria-labelledby={`aba-${aba}`}>
              {aba === 'cartoes' && <MesaDeFoco key={rodada} cartoes={deck.flashcards} />}
              {aba === 'quiz' && <Quiz key={rodada} questoes={deck.questoes} />}
              {aba === 'baixar' && <Baixar deck={deck} />}
            </div>
          </section>
        )}
      </main>

      <footer className="rodape">
        Feito por Humberto Menezes, de Manaus. Código da{' '}
        <a href="https://github.com/HMZ019/flashcards-quiz-ia-streamlit">versão Streamlit no GitHub</a>.
      </footer>
    </>
  )
}
