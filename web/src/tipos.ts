export interface Flashcard {
  pergunta: string
  resposta: string
}

export interface Questao {
  enunciado: string
  alternativas: string[]
  indice_correto: number
  explicacao: string
}

export interface Deck {
  flashcards: Flashcard[]
  questoes: Questao[]
}
