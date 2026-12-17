import type { Deck } from './tipos'

/** Deck pronto para quem quer ver o app sem criar uma chave. */
export const DECK_EXEMPLO: Deck = {
  flashcards: [
    {
      pergunta: 'Onde acontece a fotossíntese nas plantas?',
      resposta: 'Nos cloroplastos, que contêm clorofila.',
    },
    {
      pergunta: 'Qual é a função da clorofila?',
      resposta: 'Absorver a energia da luz.',
    },
    {
      pergunta: 'Quais substâncias a planta usa para produzir glicose?',
      resposta: 'Gás carbônico e água.',
    },
    {
      pergunta: 'Onde ocorre a fase clara?',
      resposta: 'Nos tilacoides, onde são produzidos ATP e NADPH.',
    },
    {
      pergunta: 'Para que serve o ciclo de Calvin?',
      resposta: 'Fixar o carbono no estroma, usando o ATP e o NADPH da fase clara.',
    },
  ],
  questoes: [
    {
      enunciado: 'Que gás a planta libera durante a fotossíntese?',
      alternativas: ['Gás carbônico', 'Oxigênio', 'Nitrogênio', 'Hidrogênio'],
      indice_correto: 1,
      explicacao: 'A planta usa gás carbônico e água e libera oxigênio.',
    },
    {
      enunciado: 'Em qual estrutura fica a clorofila?',
      alternativas: ['Mitocôndria', 'Núcleo', 'Ribossomo', 'Cloroplasto'],
      indice_correto: 3,
      explicacao: 'A clorofila fica nos cloroplastos, onde a fotossíntese acontece.',
    },
    {
      enunciado: 'O que a fase clara produz?',
      alternativas: ['ATP e NADPH', 'Glicose e água', 'Clorofila', 'Gás carbônico'],
      indice_correto: 0,
      explicacao: 'Na fase clara, nos tilacoides, são produzidos ATP e NADPH.',
    },
    {
      enunciado: 'Onde acontece o ciclo de Calvin?',
      alternativas: ['Nos tilacoides', 'No citoplasma', 'No estroma', 'Na parede celular'],
      indice_correto: 2,
      explicacao: 'O ciclo de Calvin acontece no estroma do cloroplasto.',
    },
    {
      enunciado: 'Qual é o principal produto da fotossíntese usado como energia?',
      alternativas: ['Oxigênio', 'Água', 'Clorofila', 'Glicose'],
      indice_correto: 3,
      explicacao: 'A glicose guarda a energia química produzida pela planta.',
    },
  ],
}
