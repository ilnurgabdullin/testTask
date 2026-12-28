/** Склонение существительных по числу: pluralRu(5, ['позиция', 'позиции', 'позиций']) → «позиций». */
export function pluralRu(count: number, forms: readonly [one: string, few: string, many: string]): string {
  const n = Math.abs(count) % 100
  if (n >= 11 && n <= 14) return forms[2]
  const last = n % 10
  if (last === 1) return forms[0]
  if (last >= 2 && last <= 4) return forms[1]
  return forms[2]
}

/** «1 позиция», «2 позиции», «5 позиций». */
export function positionsCount(count: number): string {
  return `${count} ${pluralRu(count, ['позиция', 'позиции', 'позиций'])}`
}

/** Родительный падеж после «из»: «из 1 позиции», «из 2 позиций», «из 10 позиций». */
export function positionsGenitive(count: number): string {
  const form = count % 10 === 1 && count % 100 !== 11 ? 'позиции' : 'позиций'
  return `${count} ${form}`
}
