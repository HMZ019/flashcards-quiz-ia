import { type FormEvent, useEffect, useId, useRef, useState } from 'react'
import { LIMITE_ARQUIVO, LIMITE_CARACTERES, gerar, mensagemDeErro } from '../api'
import type { Deck } from '../tipos'

interface Props {
  chave: string
  aoGerar: (deck: Deck, aviso: string | null) => void
  aoVerExemplo: () => void
}

export function Entrada({ chave, aoGerar, aoVerExemplo }: Props) {
  const [modo, setModo] = useState<'texto' | 'arquivo'>('texto')
  const [texto, setTexto] = useState('')
  const [arquivo, setArquivo] = useState<File | null>(null)
  const [n, setN] = useState(3)
  const [erro, setErro] = useState('')
  const [segundos, setSegundos] = useState<number | null>(null)
  const controle = useRef<AbortController | null>(null)
  const id = useId()

  const carregando = segundos !== null
  const temConteudo = modo === 'texto' ? texto.trim().length > 0 : arquivo !== null
  const podeGerar = Boolean(chave) && temConteudo && !carregando

  useEffect(() => {
    if (!carregando) return
    const relogio = setInterval(() => setSegundos((s) => (s ?? 0) + 1), 1000)
    return () => clearInterval(relogio)
  }, [carregando])

  function escolherArquivo(escolhido: File | null) {
    setErro('')
    if (escolhido && escolhido.size > LIMITE_ARQUIVO) {
      setArquivo(null)
      setErro('O arquivo passa de 4 MB. Envie um menor ou cole só o trecho que quer estudar.')
      return
    }
    setArquivo(escolhido)
  }

  async function enviar(evento: FormEvent) {
    evento.preventDefault()
    if (!podeGerar) return
    setErro('')
    setSegundos(0)
    controle.current = new AbortController()
    try {
      const entrada = { texto, arquivo: modo === 'arquivo' ? arquivo : null, n }
      const { deck, aviso } = await gerar(chave, entrada, controle.current.signal)
      aoGerar(deck, aviso)
    } catch (falha) {
      if (!controle.current.signal.aborted) setErro(mensagemDeErro(falha))
    } finally {
      setSegundos(null)
    }
  }

  return (
    <form className="painel" onSubmit={enviar} aria-labelledby={`${id}-titulo`}>
      <h2 id={`${id}-titulo`}>O que você quer estudar?</h2>

      <div className="alternador" role="group" aria-label="Tipo de entrada">
        <button type="button" aria-pressed={modo === 'texto'} onClick={() => setModo('texto')}>
          Colar texto
        </button>
        <button type="button" aria-pressed={modo === 'arquivo'} onClick={() => setModo('arquivo')}>
          Enviar PDF ou TXT
        </button>
      </div>

      {modo === 'texto' ? (
        <>
          <label htmlFor={`${id}-texto`} className="oculto">
            Texto para estudar
          </label>
          <textarea
            id={`${id}-texto`}
            rows={7}
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            placeholder="Cole aqui um resumo, um capítulo ou suas anotações."
          />
          <p className={texto.length > LIMITE_CARACTERES ? 'contador texto-vermelho' : 'contador'}>
            {texto.length.toLocaleString('pt-BR')} de {LIMITE_CARACTERES.toLocaleString('pt-BR')}{' '}
            caracteres{texto.length > LIMITE_CARACTERES && ' (o excedente será ignorado)'}
          </p>
        </>
      ) : (
        <div className="campo-arquivo">
          <label htmlFor={`${id}-arquivo`}>Arquivo PDF ou TXT, até 4 MB</label>
          <input
            id={`${id}-arquivo`}
            type="file"
            accept=".pdf,.txt,application/pdf,text/plain"
            onChange={(e) => escolherArquivo(e.target.files?.[0] ?? null)}
          />
          <p className="suave">
            {arquivo ? `Escolhido: ${arquivo.name}` : 'PDF escaneado (só imagem) não funciona.'}
          </p>
        </div>
      )}

      <label htmlFor={`${id}-n`} className="rotulo-quantidade">
        {n} {n === 1 ? 'cartão e 1 questão' : `cartões e ${n} questões`}
      </label>
      <input
        id={`${id}-n`}
        type="range"
        min={1}
        max={5}
        value={n}
        onChange={(e) => setN(Number(e.target.value))}
      />

      <div className="acoes-entrada">
        {carregando ? (
          <>
            <p className="gerando" role="status">
              Gerando... {segundos}s. Pode levar até um minuto.
            </p>
            <button type="button" className="botao-texto" onClick={() => controle.current?.abort()}>
              Cancelar
            </button>
          </>
        ) : (
          <>
            <button type="submit" className="botao-principal" disabled={!podeGerar}>
              Gerar cartões e quiz
            </button>
            <button type="button" className="botao-secundario" onClick={aoVerExemplo}>
              Ver exemplo
            </button>
          </>
        )}
      </div>
      {!chave && !carregando && (
        <p className="suave">Coloque sua chave acima para gerar. O exemplo funciona sem chave.</p>
      )}
      {erro && (
        <p className="texto-vermelho" role="alert">
          {erro}
        </p>
      )}
    </form>
  )
}
