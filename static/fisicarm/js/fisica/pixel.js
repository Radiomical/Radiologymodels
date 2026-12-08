import { rango, vuelta } from "./base.js";
import { fft } from "./fourier.js";

// El patrón asimétrico ayuda a detectar intercambios de ejes o un signo de fase incorrecto.
const original=Array.from({length:64},(_,i)=>{
    const x=i%8,y=Math.floor(i/8);
    return x===2 && y===3 ? 1 : x>=4 && x<=6 && y>=2 && y<=5 ? .65 : .1;
});
function transformar() {
    const re=original.slice(),im=Array(64).fill(0);
    for(const salto of [1,8]) for(let i=0;i<8;i++){
        const ids=Array.from({length:8},(_,j)=>i*8/salto+j*salto);
        const a=ids.map(j=>re[j]), b=ids.map(j=>im[j]);
        fft(a,b);
        ids.forEach((j,k)=>{re[j]=a[k];im[j]=b[k];});
    }
    return re.map((v,i)=>({u:i%8,v:Math.floor(i/8),a:v,b:im[i]}));
}
const k=transformar().sort((a,b)=>radio(a)-radio(b));
function radio({u,v}) {return Math.hypot(Math.min(u,8-u),Math.min(v,8-v));}

/** Inversa directa del píxel (x,y) con índices desde cero. Desde k=0 hacia la periferia.
 * Cada muestra compleja se multiplica por exp(+i2π(ux+vy)/8) y se divide entre 64. */
export function pixel(x,y,n) {
    if(![x,y,n].every(Number.isInteger)) throw new RangeError("Índice no entero");
    rango(x,0,7); rango(y,0,7); rango(n,1,64);
    const camino=[[0,0]];
    let real=0,imag=0;
    for(const {u,v,a,b} of k.slice(0,n)){
        const phi=vuelta*(u*x+v*y)/8;
        real+=(a*Math.cos(phi)-b*Math.sin(phi))/64;
        imag+=(a*Math.sin(phi)+b*Math.cos(phi))/64;
        camino.push([real,imag]);
    }
    return {real,imag,camino,original,actual:k[n-1]};
}
