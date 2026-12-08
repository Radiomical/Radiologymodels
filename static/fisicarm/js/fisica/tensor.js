import { rango, positivo, vuelta } from "./base.js";

/** Tensor de revolución en su base propia, D = diag(paralela, transversal, transversal).
 * Ángulo en el plano que contiene el eje de simetría y el gradiente unitario.
 * Difusividades en µm²/ms, b en s/mm². Sin perfusión, intercambio ni ruido. */
export function tensor(paralela,transversal,b,angulo) {
    positivo(paralela); positivo(transversal); rango(b,0);
    const rad=rango(angulo,0,180)*vuelta/360;
    const adc=paralela*Math.cos(rad)**2+transversal*Math.sin(rad)**2;
    const md=(paralela+2*transversal)/3;
    const fa=Math.abs(paralela-transversal)/Math.sqrt(paralela**2+2*transversal**2);
    return {rad,adc,md,fa,senal:Math.exp(-b*adc/1000)};
}
