import { positivo, rango, vuelta } from "./base.js";

/**
 * EPG con órdenes positivos y negativos explícitos. Cada fila almacena las partes
 * real e imaginaria de F+ = Mx+iMy, F− = Mx−iMy y Z = Mz en la base de Fourier.
 * La excitación deja M en +x. Las refocalizaciones sobre x cumplen la relación CPMG.
 * Tiempo entre ecos, T1 y T2 en ms. Ángulos en grados. Un paso de fase por semieco.
 */
export function epg({inicio,fin,esp,t1,t2,n=16}) {
    rango(inicio,0,180); rango(fin,0,180); positivo(esp); positivo(t1); positivo(t2);
    if(!Number.isInteger(n)||n<1||n>64) throw new RangeError("Longitud del tren inválida");
    const cero=2*n, longitud=4*n+1;
    const crear=()=>Array.from({length:6},()=>new Float64Array(longitud));
    let estados=crear();
    estados[0][cero]=estados[2][cero]=1;
    const e1=Math.exp(-esp/(2*t1)),e2=Math.exp(-esp/(2*t2));
    function intervalo(){
        const nuevo=crear();
        for(let k=0;k<longitud;k++){
            // El gradiente traslada F+ y F− en sentidos opuestos y deja Z en su orden.
            for(let j=0;j<2;j++){
                if(k+1<longitud) nuevo[j][k+1]=estados[j][k]*e2;
                if(k>0) nuevo[j+2][k-1]=estados[j+2][k]*e2;
                nuevo[j+4][k]=estados[j+4][k]*e1;
            }
        }
        nuevo[4][cero]+=1-e1;
        estados=nuevo;
    }
    function pulso(angulo){
        const rad=angulo*vuelta/360, c=Math.cos(rad), s=Math.sin(rad);
        const a=(1+c)/2,b=(1-c)/2;
        const [pr,pi,mr,mi,zr,zi]=estados;
        for(let k=0;k<longitud;k++){
            // Rotación RF alrededor de x. Leer las tres componentes antes de sobrescribirlas.
            const p=pr[k],q=pi[k],m=mr[k],l=mi[k],z=zr[k],w=zi[k];
            pr[k]=a*p+b*m+s*w; pi[k]=a*q+b*l-s*z;
            mr[k]=b*p+a*m-s*w; mi[k]=b*q+a*l+s*z;
            zr[k]=c*z+s*(q-l)/2; zi[k]=c*w-s*(p-m)/2;
        }
    }
    return Array.from({length:n},(_,i)=>{
        const angulo=inicio+(fin-inicio)*i/Math.max(1,n-1);
        intervalo(); pulso(angulo); intervalo();
        const [pr,pi,,,zr,zi]=estados;
        // Orden cero transversal observable. Z no uniforme representa coherencia almacenada.
        const transversal=Array.from(pr,(v,k)=>Math.hypot(v,pi[k]));
        const longitudinal=Array.from(zr,(v,k)=>Math.hypot(v,zi[k]));
        const almacenada=Math.sqrt(longitudinal.reduce((s,v,k)=>k===cero?s:s+v*v,0));
        return {angulo,eco:transversal[cero],ideal:Math.exp(-(i+1)*esp/t2),almacenada,transversal,longitudinal};
    });
}
