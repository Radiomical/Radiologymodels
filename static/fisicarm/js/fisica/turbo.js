import { positivo, rango } from "./base.js";
import { lado, patron, plano } from "./espacio.js";

// Transformar una sola vez. Las copias de trabajo evitan que una instancia altere otra.
const original=patron(0), kReal=original.slice(), kImag=new Float64Array(original.length);
plano(kReal,kImag,false);

/** Esquema lineal segmentado y cíclico. Cada eco cubre un bloque de Ny/ETL líneas.
 * Se desplaza el orden para que ky=0 caiga en el eco elegido. T2 e intervalo en ms.
 * Ecos ideales, sin vías estimuladas. Magnitud normalizada al equilibrio. */
export function tren({factor,central,esp,t2}) {
    if(![1,2,4,8,16,32].includes(factor)||!Number.isInteger(central)) throw new RangeError("Tren inválido");
    rango(central,1,factor); positivo(esp); positivo(t2);
    const trenes=lado/factor, te=central*esp;
    const re=kReal.slice(), im=kImag.slice(), ecos=[];
    for(let fila=0;fila<lado;fila++){
        // La FFT guarda ky=0 en la fila cero. Centrar la banda que contiene esa línea.
        const bloque=Math.floor(((fila+Math.floor(trenes/2))%lado)/trenes);
        const eco=1+(bloque+central-1)%factor;
        ecos.push(eco);
        const peso=Math.exp(-eco*esp/t2);
        for(let i=fila*lado;i<(fila+1)*lado;i++){
            re[i]*=peso;
            im[i]*=peso;
        }
    }
    plano(re,im,true);
    const salida=re.map((v,i)=>Math.hypot(v,im[i]));
    const referencia=original.map(v=>v*Math.exp(-te/t2));
    return {ecos,te,trenes,salida,referencia,lado};
}
