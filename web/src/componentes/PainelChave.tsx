import { type FormEvent, useId, useState } from 'react'
import { mensagemDeErro, testarChave } from '../api'

type Estado = { tipo: 'parado' } | { tipo: 'testando' } | { tipo: 'ok' } | { tipo: 'erro'; texto: string }

interface Props {
  chave: string
  aoMudar: (chave: string) => void
}

export function PainelChave({ chave, aoMudar }: Props) {
  const [estado, setEstado] = useState<Estado>({ tipo: 'parado' })
  const [aberto, setAberto] = useState(!chave)
  const idCampo = useId()

  async function testar(evento: FormEvent) {
    evento.preventDefault()
    if (!chave) return
    setEstado({ tipo: 'testando' })
    try {
      await testarChave(chave)
      setEstado({ tipo: 'ok' })
      setAberto(false)
    } catch (erro) {
      setEstado({ tipo: 'erro', texto: mensagemDeErro(erro) })
    }
  }

  function esquecer() {
    aoMudar('')
    setEstado({ tipo: 'parado' })
    setAberto(true)
  }

  if (!aberto && chave) {
    return (
      <section className="painel painel-fechado" aria-label="Chave do Gemini">
        <p>
          <span className="ponto-verde" aria-hidden="true" />
          {estado.tipo === 'ok' ? 'Chave funcionando.' : 'Chave colocada.'} Ela some quando você
          fechar esta aba.
        </p>
        <button type="button" className="botao-texto" onClick={() => setAberto(true)}>
          Trocar chave
        </button>
      </section>
    )
  }

  return (
    <form className="painel" aria-labelledby={`${idCampo}-titulo`} onSubmit={testar}>
      <h2 id={`${idCampo}-titulo`}>Use sua chave grátis do Gemini</h2>
      <p className="suave">Leva cerca de um minuto. Sem chave, você ainda pode ver o exemplo.</p>

      <ol className="passos">
        <li>
          Abra o{' '}
          <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener noreferrer">
            Google AI Studio
          </a>{' '}
          e entre com sua conta Google.
        </li>
        <li>
          Clique em <strong>Create API key</strong> (criar chave de API).
        </li>
        <li>Copie a chave e cole no campo abaixo.</li>
      </ol>

      <label htmlFor={idCampo}>Sua chave do Gemini</label>
      <div className="linha-campo">
        <input
          id={idCampo}
          type="password"
          autoComplete="off"
          spellCheck={false}
          value={chave}
          onChange={(e) => {
            aoMudar(e.target.value.trim())
            setEstado({ tipo: 'parado' })
          }}
          placeholder="Cole aqui"
        />
        <button
          type="submit"
          className="botao-secundario"
          disabled={!chave || estado.tipo === 'testando'}
        >
          {estado.tipo === 'testando' ? 'Testando...' : 'Testar chave'}
        </button>
        {chave && (
          <button type="button" className="botao-texto" onClick={esquecer}>
            Apagar
          </button>
        )}
      </div>

      <p className="status" role="status">
        {estado.tipo === 'ok' && <span className="texto-verde">Chave funcionando.</span>}
        {estado.tipo === 'erro' && <span className="texto-vermelho">{estado.texto}</span>}
      </p>

      <p className="nota">
        A chave fica só nesta aba e some ao fechá-la. Ela passa pelo servidor apenas para falar com o
        Gemini e não é guardada. No plano grátis, o Google pode usar o conteúdo enviado: não envie
        dados pessoais.
      </p>
    </form>
  )
}
