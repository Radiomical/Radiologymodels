/**
 * Modelo monoexponencial tras un pulso ideal de 90° desde el equilibrio.
 * t, T1 y T2 se expresan en ms. Ambos resultados son fracciones de M₀.
 * La magnitud transversal modela T2 intrínseco, sin inhomogeneidad estática.
 */
export function magnetizacion(t, t1, t2) {
    if (![t, t1, t2].every(Number.isFinite) || t < 0 || t1 <= 0 || t2 <= 0) {
        throw new RangeError("El tiempo debe ser no negativo y T1 y T2 deben ser positivos y finitos.");
    }
    // expm1 conserva precisión cerca del origen cuando t es muy pequeño.
    return { mz: -Math.expm1(-t / t1), mxy: Math.exp(-t / t2) };
}

/** Muestreo más denso cerca del pulso para resolver el descenso rápido de T2. */
export function curvas(t1, t2, duracion) {
    if (!Number.isFinite(duracion) || duracion <= 0) throw new RangeError("Duración inválida.");
    return Array.from({length: 401}, (_, i) => {
        const t = duracion * (i / 400) ** 2;
        return { t, ...magnetizacion(t, t1, t2) };
    });
}
