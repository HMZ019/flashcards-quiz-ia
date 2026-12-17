import { useCallback, useEffect, useState } from 'react'
import type { Flashcard } from '../tipos'

interface Props {
  cartoes: Flashcard[]
}

const inicio = (total: number) => Array.from({ length: total }, (_, i) => i)

/** Um cartão por vez: "Já sei" tira da pilha, "Revisar de novo" manda para o fim. */
export function MesaDeFoco({ cartoes }: Props) {
  const [fila, setFila] = useState(() => inicio(cartoes.length))
  const [virado, setVirado] = useState(false)
  const total = cartoes.length
  const sabidos = total - fila.length
  const atual = fila.length > 0 ? cartoes[fila[0]] : null

  const marcar = useCallback(
    (sei: boolean) => {
      setFila(([primeiro, ...resto]) => (sei ? resto : [...resto, primeiro]))
      setVirado(false)
    },
    [],
  )

  useEffect(() => {
    function tecla(evento: KeyboardEvent) {
      const alvo = evento.target as HTMLElement
      if (alvo.closest('input, textarea, select, [contenteditable]')) return
      if (!atual) return
      if (evento.key === ' ' && !alvo.closest('button, a')) {
        evento.preventDefault()
        setVirado((v) => !v)
      } else if (virado && evento.key === '1') marcar(false)
      else if (virado && evento.key === '2') marcar(true)
    }
    window.addEventListener('keydown', tecla)
    return () => window.removeEventListener('keydown', tecla)
  }, [atual, virado, marcar])

  if (!atual) {
    return (
      <div className="mesa-fim">
        <p className="placar-grande">
          {total}
          <span> de {total}</span>
        </p>
        <p>Você marcou todos os cartões como "já sei".</p>
        <button type="button" className="botao-principal" onClick={() => setFila(inicio(total))}>
          Estudar de novo
        </button>
      </div>
    )
  }

  return (
    <div className="mesa">
      <div>
        <div className="palco">
          {fila.length > 2 && <div className="pilha pilha-2" aria-hidden="true" />}
          {fila.length > 1 && <div className="pilha pilha-1" aria-hidden="true" />}
          <button
            type="button"
            className={virado ? 'cartao virado' : 'cartao'}
            onClick={() => setVirado((v) => !v)}
            aria-label={virado ? `Resposta: ${atual.resposta}. Clique para ver a pergunta.` : `Pergunta: ${atual.pergunta}. Clique para ver a resposta.`}
          >
            <span className="face frente" aria-hidden="true">
              <span className="topo-cartao">
                <span>Pergunta</span>
                <span>Faltam {fila.length}</span>
              </span>
              <span className="texto-cartao">{atual.pergunta}</span>
              <span className="rodape-cartao">Clique ou aperte Espaço para virar</span>
            </span>
            <span className="face verso" aria-hidden="true">
              <span className="topo-cartao">
                <span>Resposta</span>
              </span>
              <span className="texto-cartao">{atual.resposta}</span>
              <span className="rodape-cartao">Você sabia?</span>
            </span>
          </button>
        </div>

        <div className="acoes-mesa">
          {virado ? (
            <>
              <button type="button" className="botao-escuro" onClick={() => marcar(false)}>
                Revisar de novo
              </button>
              <button type="button" className="botao-verde" onClick={() => marcar(true)}>
                Já sei
              </button>
            </>
          ) : (
            <button type="button" className="botao-escuro" onClick={() => setVirado(true)}>
              Ver resposta
            </button>
          )}
        </div>
      </div>

      <aside className="lado-mesa">
        <p className="placar-grande" aria-live="polite">
          {sabidos}
          <span> de {total} que já sei</span>
        </p>
        <ul className="atalhos">
          <li>
            <kbd>Espaço</kbd> vira o cartão
          </li>
          <li>
            <kbd>1</kbd> revisar de novo, <kbd>2</kbd> já sei
          </li>
          <li>Os de revisar voltam no fim da pilha</li>
        </ul>
      </aside>
    </div>
  )
}
