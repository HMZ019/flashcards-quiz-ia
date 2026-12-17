import { useId, useState } from 'react'
import type { Questao } from '../tipos'

interface Props {
  questoes: Questao[]
}

const LETRAS = ['A', 'B', 'C', 'D']
const todas = (total: number) => Array.from({ length: total }, (_, i) => i)

export function Quiz({ questoes }: Props) {
  const [visiveis, setVisiveis] = useState(() => todas(questoes.length))
  const [respostas, setRespostas] = useState<Record<number, number>>({})
  const id = useId()

  const respondidas = visiveis.filter((i) => i in respostas)
  const erradas = respondidas.filter((i) => respostas[i] !== questoes[i].indice_correto)
  const acertos = respondidas.length - erradas.length
  const terminou = respondidas.length === visiveis.length

  function refazer(lista: number[]) {
    setVisiveis(lista)
    setRespostas({})
  }

  return (
    <div className="quiz">
      <div className="placar-quiz">
        <p aria-live="polite">
          Acertos: {acertos} de {visiveis.length}
        </p>
        <div
          className="barra"
          role="progressbar"
          aria-label="Acertos"
          aria-valuemin={0}
          aria-valuemax={visiveis.length}
          aria-valuenow={acertos}
        >
          <span style={{ width: `${(acertos / visiveis.length) * 100}%` }} />
        </div>
      </div>

      {visiveis.map((indice, posicao) => {
        const questao = questoes[indice]
        const escolha = respostas[indice]
        const respondeu = escolha !== undefined
        return (
          <fieldset key={indice} className="questao" disabled={respondeu}>
            <legend>
              <span className="numero">Questão {posicao + 1}</span>
              {questao.enunciado}
            </legend>
            {questao.alternativas.map((alternativa, i) => {
              let classe = 'alternativa'
              if (respondeu && i === questao.indice_correto) classe += ' certa'
              else if (respondeu && i === escolha) classe += ' errada'
              return (
                <label key={i} className={classe}>
                  <input
                    type="radio"
                    name={`${id}-${indice}`}
                    checked={escolha === i}
                    onChange={() => setRespostas((r) => ({ ...r, [indice]: i }))}
                  />
                  <span className="letra" aria-hidden="true">
                    {LETRAS[i]}
                  </span>
                  {alternativa}
                </label>
              )
            })}
            {respondeu && (
              <div className="retorno" role="status">
                <strong className={escolha === questao.indice_correto ? 'texto-verde' : 'texto-vermelho'}>
                  {escolha === questao.indice_correto ? 'Certa!' : 'Errada.'}
                </strong>{' '}
                {questao.explicacao}
              </div>
            )}
          </fieldset>
        )
      })}

      {terminou && (
        <div className="fim-quiz">
          <p>
            Você acertou {acertos} de {visiveis.length}.
          </p>
          <div className="acoes-mesa">
            {erradas.length > 0 && (
              <button type="button" className="botao-principal" onClick={() => refazer(erradas)}>
                Refazer só as que errei ({erradas.length})
              </button>
            )}
            <button type="button" className="botao-escuro" onClick={() => refazer(todas(questoes.length))}>
              Refazer tudo
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
