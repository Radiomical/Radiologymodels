import { rango } from "./base.js";
import { fft } from "./fourier.js";

export const lado = 128;
// La transformada 2D es separable. Primero se recorren las filas y luego las columnas.
export function plano(re, im, inversa) {
    const a = new Float64Array(lado), b = new Float64Array(lado);
    for (const salto of [1,lado]) {
        for (let i=0; i<lado; i++) {
            const base = salto === 1 ? i*lado : i;
            for (let j=0; j<lado; j++) {
                a[j] = re[base+j*salto];
                b[j] = im[base+j*salto];
            }
            fft(a,b,inversa);
            for (let j=0; j<lado; j++) {
                re[base+j*salto] = a[j];
                im[base+j*salto] = b[j];
            }
        }
    }
}

/** Patrón sintético en unidades relativas. El segundo patrón separa dos frecuencias conocidas. */
export function patron(tipo) {
    return Float64Array.from({length:lado*lado}, (_,i) => {
        const x = i%lado-64, y = Math.floor(i/lado)-64;
        if (tipo === 1) return .5+.22*Math.cos(Math.PI*x/4)+.22*Math.cos(Math.PI*y/16);
        if ((x/48)**2+(y/56)**2>1) return 0;
        if ((x/44)**2+(y/52)**2>1) return .97;
        if ((x+16)**2+(y+14)**2<15**2) return .13;
        if ((x-17)**2+(y+13)**2<9**2) return .85;
        if (y>11 && y<28 && Math.abs(x)<27 && Math.abs(x)%6<2) return .92;
        return .54;
    });
}

/**
 * Máscara circular en ciclos por campo de visión. Centro y periferia son complementarios.
 * El bin de frecuencia cero se coloca en el centro solo al presentar el espacio k.
 * Sin ruido, sin bobinas múltiples. Ventana fija para original y magnitud reconstruida.
 */
export function reconstruir({radio,modo,tipo}) {
    rango(radio,0,91);
    if (![0,1,2].includes(modo) || ![0,1].includes(tipo)) throw new RangeError("Máscara o patrón inválido");
    const original = patron(tipo), re = original.slice(), im = new Float64Array(re.length);
    plano(re,im,false);
    const mapa = new Float64Array(re.length);
    let muestras = 0, energia = 0, total = 0;
    for (let i=0; i<re.length; i++) {
        const x = (i%lado+64)%lado, y = (Math.floor(i/lado)+64)%lado;
        const central = Math.hypot(x-64,y-64) <= radio;
        const potencia = re[i]**2+im[i]**2;
        total += potencia;
        if (modo === 0 || (modo === 1) === central) {
            energia += potencia;
            muestras++;
            mapa[y*lado+x] = Math.log1p(Math.sqrt(potencia))/Math.log1p(re.length);
        } else {
            re[i] = im[i] = 0;
        }
    }
    plano(re,im,true);
    const resultado = re.map((v,i)=>Math.hypot(v,im[i]));
    const error = Math.sqrt(resultado.reduce((s,v,i)=>s+(v-original[i])**2,0)/re.length);
    return {original,mapa,resultado,muestras,energia:energia/total,error};
}
