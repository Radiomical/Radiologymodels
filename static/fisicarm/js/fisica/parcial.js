import { rango, positivo } from "./base.js";

/** Vóxel de perfil rectangular. Frontera en x=0 y regiones homogéneas semiinfinitas.
 * Centro y anchura en mm. La altura común en las otras dos dimensiones se cancela. */
export function mezcla(centro,ancho) {
    rango(centro,-50,50); positivo(ancho);
    const a=Math.max(0,Math.min(1,.5-centro/ancho));
    return {a,b:1-a};
}

/** Líneas lorentzianas en absorción, en fase. Ancho a media altura y frecuencia en Hz. */
export function espectros(f,ancho,fraccion) {
    rango(fraccion,0,1); positivo(ancho); rango(f,-500,500);
    const pico=c=>1/(1+(2*(f-c)/ancho)**2);
    const a=fraccion*(pico(-35)+.2*pico(30));
    const b=(1-fraccion)*(.15*pico(-35)+.9*pico(30));
    return {a,b,total:a+b};
}
