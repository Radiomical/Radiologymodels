import { positivo, rango, vuelta } from "./base.js";
import { fft } from "./fourier.js";

/** FID de 256 muestras complejas a 512 Hz. Dos tonos, T2* de 90 ms.
 * Deriva total en Hz y grados, repartida simétricamente entre adquisiciones.
 * Se corrige cada repetición con el giro inverso conocido antes de promediar. */
export function alinear({hz,grados,n,correccion}) {
    rango(hz,0,60); rango(grados,0,360); rango(n,2,32);
    if(!Number.isInteger(n)||![0,1,2,3].includes(correccion)) throw new RangeError("Serie inválida");
    const crear=()=>[new Float64Array(256),new Float64Array(256)];
    const ref=crear(), cruda=crear(), corregida=crear();
    let error=0;
    for(let i=0;i<256;i++){
        const t=i/512, env=Math.exp(-t/.09);
        const x=env*(Math.cos(vuelta*24*t)+.55*Math.cos(vuelta*38*t));
        const y=env*(Math.sin(vuelta*24*t)-.55*Math.sin(vuelta*38*t));
        ref[0][i]=x; ref[1][i]=y;
        for(let j=0;j<n;j++){
            const paso=j/(n-1)-.5;
            const df=paso*vuelta*hz*t, phi=paso*vuelta*grados/360;
            const a=x*Math.cos(df+phi)-y*Math.sin(df+phi);
            const b=x*Math.sin(df+phi)+y*Math.cos(df+phi);
            cruda[0][i]+=a/n; cruda[1][i]+=b/n;
            const ajuste=(correccion&1?df:0)+(correccion&2?phi:0);
            corregida[0][i]+=(a*Math.cos(ajuste)+b*Math.sin(ajuste))/n;
            corregida[1][i]+=(b*Math.cos(ajuste)-a*Math.sin(ajuste))/n;
        }
        error+=(x-corregida[0][i])**2+(y-corregida[1][i])**2;
    }
    function espectro([a,b]){
        const re=a.slice(),im=b.slice();
        fft(re,im);
        return Array.from({length:101},(_,i)=>{
            const k=(i-50+256)%256;
            return [2*i-100,Math.hypot(re[k],im[k])/256];
        });
    }
    const espectros=[ref,cruda,corregida].map(espectro);
    const picos=espectros.map(s=>Math.max(...s.map(v=>v[1])));
    return {ref,cruda,corregida,espectros,picos,error:Math.sqrt(error/positivo(ref[0].length))};
}
