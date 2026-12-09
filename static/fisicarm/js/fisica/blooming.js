import { rango, positivo, gammaHz, vuelta } from "./base.js";

export const lado=48, pixel=.5, radio=3;

/** Corte central x-z en mm, B₀ vertical en T, contraste de susceptibilidad en ppm.
 * Perturbación exterior de una esfera homogénea en µT, primer orden en Δχ.
 * El interior es una fuente sin señal. No se asigna un valor de campo a ese interior. */
export function campoEsfera(x,z,b0,chi) {
    positivo(b0); rango(chi,-5,5);
    const r=Math.hypot(x,z);
    if(!Number.isFinite(r)) throw new RangeError("Posición inválida");
    if(r<radio) return null;
    return b0*chi/3*(radio/r)**3*(3*(z/r)**2-1);
}

// Geometría invariable. Precalcular las contribuciones de 8 × 8 subpíxeles por celda.
const posicion=i=>(i+.5-lado/2)*pixel;
const geometria=Array.from({length:lado*lado},(_,i)=>{
    const x=posicion(i%lado), z=-posicion(Math.floor(i/lado)), valores=[];
    for(let j=0;j<8;j++) for(let k=0;k<8;k++){
        const valor=campoEsfera(x+(j-3.5)*pixel/8,z+(k-3.5)*pixel/8,1,1);
        if(valor!==null) valores.push(valor);
    }
    return {centro:campoEsfera(x,z,1,1),valores};
});

/** Promedio complejo intrapíxel, TE en ms. La máscara oscura usa un umbral de magnitud.
 * El área incluye la fuente sin señal y los píxeles exteriores que cruzan el umbral. */
export function blooming({b0,chi,te,umbral}) {
    rango(b0,1,3); rango(chi,-1,1); rango(te,0,60); rango(umbral,.1,.9);
    const escala=vuelta*gammaHz*1e-6*te/1000*b0*chi;
    const campo=[],fase=[],magnitud=[];
    let oscuros=0;
    for(const celda of geometria){
        let x=0,y=0;
        for(const valor of celda.valores){
            x+=Math.cos(escala*valor);
            y+=Math.sin(escala*valor);
        }
        const m=Math.hypot(x,y)/64;
        campo.push(celda.centro===null?null:celda.centro*b0*chi);
        fase.push(m<1e-6?null:Math.atan2(y,x));
        magnitud.push(m);
        if(m<umbral) oscuros++;
    }
    return {campo,fase,magnitud,area:oscuros*pixel**2};
}
