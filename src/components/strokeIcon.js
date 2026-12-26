import { h } from 'vue'

// Ícone de traço a partir do `d` de um <path>. É uma função de render e não
// `{ template: '...' }` porque o build do Vue usado pelo Vite não traz o
// compilador de templates: um template em string não desenha nada.
export const strokeIcon = (d) => () =>
  h('svg', { fill: 'none', stroke: 'currentColor', viewBox: '0 0 24 24' }, [
    h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': 2, d })
  ])
