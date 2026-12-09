import { positivo, rango, vuelta } from "./base.js";

/** GRE con spoiling completo. TE fijo absorbido en la amplitud normalizada.
 * Ángulos en grados, TR y T1 en ms. La escala B₁ multiplica al ángulo nominal. */
export function gre(angulo,tr,t1) {
    const a=rango(angulo,0,89)*vuelta/360, e=Math.exp(-positivo(tr)/positivo(t1));
    return Math.sin(a)*(1-e)/(1-e*Math.cos(a));
}

/** Ajuste de dos puntos. Si se corrige B₁ se usan los ángulos efectivos conocidos. */
export function vfa({a,b,tr,t1,escala,corregir}) {
    rango(escala,.5,1.5);
    const medidas=[a,b].map(angulo=>{
        rango(angulo,1,45);
        const s=gre(angulo*escala,tr,t1);
        const rad=angulo*(corregir?escala:1)*vuelta/360;
        return {angulo,s,x:s/Math.tan(rad),y:s/Math.sin(rad)};
    });
    const [u,v]=medidas;
    if(Math.abs(u.x-v.x)<1e-12) return {medidas,estimado:null};
    const pendiente=(u.y-v.y)/(u.x-v.x);
    const estimado=pendiente>0 && pendiente<1 ? -tr/Math.log(pendiente) : null;
    return {medidas,estimado,pendiente};
}
