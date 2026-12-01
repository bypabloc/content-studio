import { cn } from 'cn'

// Las barras del medidor: alto (de 16) de cada una, de izquierda a derecha. La del centro es la «luz piloto».
const BARS = [6, 11, 16, 9, 4] as const

/**
 * Marca de la app (spec 040): un medidor de nivel de cinco barras en el acento, con la del pico encendida, y el nombre
 * en la fuente de títulos, como el `h1` de la ventana. El nombre llega traducido; el dibujo es decorativo (`aria-hidden`).
 *
 * @author Pablo Contreras
 * @since 2026/12/01
 */
export function UIBrand({ name, className }: { name: string; className?: string }): React.JSX.Element {
  return (
    <span className={cn('inline-flex items-center gap-2.5', className)}>
      <span aria-hidden="true" className="grid size-7 shrink-0 place-items-center rounded-md bg-foreground text-primary dark:bg-card dark:ring-1 dark:ring-border">
        <svg viewBox="0 0 20 16" className="h-3.5 w-4" fill="currentColor">
          {BARS.map((height, index) => (
            <rect key={index} x={index * 4} y={16 - height} width="2.4" height={height} rx="1.2" opacity={index === 2 ? 1 : 0.55} />
          ))}
        </svg>
      </span>
      <h1 className="ui-typography-subtitle-2 leading-none text-foreground">{name}</h1>
    </span>
  )
}
