import type { Deck } from './tipos'

export const LIMITE_ARQUIVO = 4 * 1024 * 1024
export const LIMITE_CARACTERES = 20_000

/** Erro com mensagem pronta para mostrar na tela. */
export class ErroApi extends Error {}

export function mensagemDeErro(erro: unknown): string {
  if (erro instanceof ErroApi) return erro.message
  return 'Sem conexão com o servidor. Confira sua internet e tente de novo.'
}

async function falhar(resposta: Response): Promise<never> {
  let mensagem = 'Algo deu errado. Tente de novo.'
  try {
    const corpo = await resposta.json()
    if (typeof corpo.detail === 'string') mensagem = corpo.detail
    else if (resposta.status === 422) mensagem = 'Confira os dados enviados.'
  } catch {
    if (resposta.status === 504) mensagem = 'O Gemini demorou demais. Tente com menos itens.'
  }
  throw new ErroApi(mensagem)
}

export interface Entrada {
  texto: string
  arquivo: File | null
  n: number
}

export async function gerar(chave: string, entrada: Entrada, sinal: AbortSignal) {
  const dados = new FormData()
  dados.append('n', String(entrada.n))
  if (entrada.arquivo) dados.append('arquivo', entrada.arquivo)
  else dados.append('texto', entrada.texto)

  const resposta = await fetch('/api/gerar', {
    method: 'POST',
    headers: { 'X-Gemini-Key': chave },
    body: dados,
    signal: sinal,
  })
  if (!resposta.ok) await falhar(resposta)
  return (await resposta.json()) as { deck: Deck; aviso: string | null }
}

export async function testarChave(chave: string) {
  const resposta = await fetch('/api/testar-chave', {
    method: 'POST',
    headers: { 'X-Gemini-Key': chave },
  })
  if (!resposta.ok) await falhar(resposta)
}

export async function baixar(deck: Deck, nome: string) {
  const resposta = await fetch(`/api/exportar/${nome}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(deck),
  })
  if (!resposta.ok) await falhar(resposta)
  const url = URL.createObjectURL(await resposta.blob())
  const link = document.createElement('a')
  link.href = url
  link.download = nome
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
