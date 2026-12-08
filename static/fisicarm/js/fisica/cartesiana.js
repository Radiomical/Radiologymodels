import { positivo, rango } from "./base.js";

/** Una línea completa por TR (ms), un promedio. En 2D se mide un corte.
 * En 3D se termina cada plano ky antes de avanzar a la siguiente partición kz. */
export function adquirir({ny,nz,tr,volumen,linea}) {
    if (![ny,nz,linea].every(Number.isInteger) || ![0,1].includes(volumen)) throw new RangeError("Índices inválidos");
    const planos = volumen ? positivo(nz) : 1;
    const total = positivo(ny)*planos;
    rango(linea,0,total);
    const plano = Math.max(0,Math.ceil(linea/ny)-1);
    return {total,planos,plano,fila:linea-plano*ny,segundos:total*positivo(tr)/1000,
        transcurrido:linea*tr/1000,muestras:linea*260};
}
