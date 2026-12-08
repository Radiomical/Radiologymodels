/** Frecuencia protónica en Hz/T. Usar 2π adicional solo para radianes. */
export const gammaHz = 42.58e6;
export const vuelta = 2 * Math.PI;

/** Rechaza magnitudes no finitas antes de dibujar. Los extremos están incluidos. */
export function rango(valor, minimo, maximo = Infinity) {
    if (!Number.isFinite(valor) || valor < minimo || valor > maximo) {
        throw new RangeError("Magnitud fuera del dominio del modelo");
    }
    return valor;
}

export function positivo(valor) {
    return rango(valor, Number.MIN_VALUE);
}
