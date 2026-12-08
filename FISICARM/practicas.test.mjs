import test from "node:test";
import assert from "node:assert/strict";
import { fft } from "../static/fisicarm/js/fisica/fourier.js";
import { espectro } from "../static/fisicarm/js/fisica/espectro.js";
import { anular, recuperar } from "../static/fisicarm/js/fisica/inversion.js";
import { nutacion } from "../static/fisicarm/js/fisica/nutacion.js";
import { senal } from "../static/fisicarm/js/fisica/contraste.js";
import { codificar } from "../static/fisicarm/js/fisica/gradiente.js";
import { reconstruir } from "../static/fisicarm/js/fisica/espacio.js";
import { valorB, atenuacion, estimar } from "../static/fisicarm/js/fisica/difusion.js";
import { precesion } from "../static/fisicarm/js/fisica/precesion.js";
import { corte } from "../static/fisicarm/js/fisica/corte.js";
import { lectura, franjas } from "../static/fisicarm/js/fisica/muestreo.js";

function cerca(a,b,tol=1e-10) {
    assert.ok(Math.abs(a-b)<tol, a+" difiere de "+b);
}

test("FFT compleja frente a la definición directa y su inversa",()=>{
    const a=[2,-1,3,7,0,1,2,-4], b=[2,2,0,-1,1,0,0,1];
    const re=a.slice(), im=b.slice();
    fft(re,im);
    for (let k=0;k<8;k++) {
        let x=0,y=0;
        for (let j=0;j<8;j++) {
            const fase=-2*Math.PI*k*j/8;
            x+=a[j]*Math.cos(fase)-b[j]*Math.sin(fase);
            y+=a[j]*Math.sin(fase)+b[j]*Math.cos(fase);
        }
        cerca(re[k],x);
        cerca(im[k],y);
    }
    fft(re,im,true);
    a.forEach((v,i)=>{ cerca(re[i],v); cerca(im[i],b[i]); });
});

const fid={fa:-40,fb:80,aa:1,ab:0,pa:0,pb:0,t2:80,ruido:0};
test("E02 · signo, desplazamiento de siete intervalos y normalización de la FFT",()=>{
    for (const fa of [-40,-26,80]) {
        const e=espectro({...fid,fa});
        assert.equal(e.pico[0],fa);
        const r=Math.exp(-1/(1024*.08));
        cerca(e.pico[1],(1-r**512)/(512*(1-r)));
        cerca(Math.hypot(e.real[96],e.imag[96]),r**96);
    }
});
test("E02 · interferencia destructiva, fase y ruido repetible",()=>{
    const e=espectro({...fid,fb:fid.fa,ab:1,pb:180});
    cerca(e.pico[1],0);
    assert.equal(e.fasePico,null);
    cerca(espectro({...fid,pa:90}).imag[0],1);
    const ruido=()=>espectro({...fid,ruido:.1}).real;
    assert.deepEqual(ruido(),ruido());
    assert.notEqual(ruido()[0],1);
});
test("E02 · una fase global gira el pico y conserva todas las magnitudes",()=>{
    const original=espectro(fid);
    for (const pa of [-90,35,135]) {
        const cambio=espectro({...fid,pa});
        cerca(cambio.fasePico,pa);
        cambio.magnitud.forEach((v,i)=>cerca(v[1],original.magnitud[i][1]));
    }
});
test("E03 · inversión desde −M₀, cruce y recuperación",()=>{
    for (const t of [100,300,3500,5000]) {
        cerca(recuperar(0,t),-1);
        cerca(recuperar(anular(t),t),0);
        cerca(recuperar(40*t,t),1);
    }
});
test("E04 · giro de 90°, área constante y conservación de la norma",()=>{
    const b=1e3/(4*42.58);
    cerca(nutacion(b,1).grados,90);
    cerca(nutacion(2*b,.5).x,1);
    cerca(nutacion(b,2).z,-1);
    const e=nutacion(17.5,2.4);
    cerca(Math.hypot(e.x,e.z),1);
});
test("E05 · señal relativa, igualdad de tejidos y cambio de contraste",()=>{
    const a=(tr,te)=>senal(tr,te,600,60,.9), b=(tr,te)=>senal(tr,te,1400,120,1);
    cerca(senal(1000,100,1000,100,1),(1-1/Math.E)/Math.E);
    cerca(a(500,15)-senal(500,15,600,60,.9),0);
    assert.ok(a(500,15)>b(500,15) && a(4500,100)<b(4500,100));
    cerca(senal(500,20,600,60,0),0);
});
test("E06 · frecuencia en Hz, memoria de fase y área opuesta",()=>{
    const p={g:2,d:2,espera:2,compensar:1};
    cerca(codificar(p,1,10).frecuencia,851.6);
    cerca(codificar(p,2,10).frecuencia,0);
    cerca(codificar(p,3,10).fase,2*Math.PI*851.6*.002);
    cerca(codificar(p,3,-10).fase,-codificar(p,2,10).fase);
    cerca(codificar(p,6,10).fase,0);
    cerca(codificar({...p,compensar:0},12,10).area,4);
});
test("E07 · reconstrucción completa de dos patrones y máscaras complementarias",()=>{
    for (const tipo of [0,1]) {
        const aplicar=modo=>reconstruir({modo,radio:10,tipo});
        const total=aplicar(0), centro=aplicar(1), exterior=aplicar(2);
        cerca(total.error,0);
        cerca(centro.energia+exterior.energia,1);
        assert.equal(centro.muestras+exterior.muestras,128**2);
    }
});
test("E07 · la media y las componentes de 4 y 16 ciclos aparecen a sus radios",()=>{
    const filtrar=radio=>reconstruir({tipo:1,radio,modo:1});
    cerca(filtrar(0).resultado[0],.5);
    cerca(filtrar(3).resultado[0],.5);
    cerca(filtrar(4).resultado[0],.72);
    cerca(filtrar(16).resultado[0],.94);
    cerca(filtrar(16).error,0);
});
test("E08 · unidades de b, dependencia cuadrática y estimación de ADC",()=>{
    const b=valorB(35,18,40);
    cerca(b,965.897555315,1e-8);
    cerca(valorB(20,18,40)*4,valorB(40,18,40));
    cerca(atenuacion(0,.001),1);
    assert.equal(estimar(0,1),null);
    cerca(estimar(b,atenuacion(b,.0007)),.0007);
});
test("E09 · Larmor, resonancia y cambio de sentido en la referencia",()=>{
    const e=precesion(1.5,63.87,10);
    cerca(e.rel,0);
    cerca(e.lab,2*Math.PI*.6387);
    cerca(precesion(1.5,71.87,10).rel,-2*Math.PI*.08);
});
test("E10 · banda, polaridad y bordes de corte",()=>{
    const e=corte(10,2000,3000);
    cerca(e.grosor,2000/425.8);
    cerca(e.grosor*2,corte(10,4000,3000).grosor);
    cerca(e.min,-corte(-10,2000,3000).max);
    cerca(e.centro,corte(10,4000,3000).centro);
});
test("E11 · reciprocidad de banda y tiempo, FOV constante e interpolación",()=>{
    const e=lectura(240,64,{g:10});
    cerca(e.pixel,3.75);
    cerca(e.banda,102192);
    // Convertir µs a segundos antes de comprobar la identidad adimensional.
    cerca(e.dt*1e-6*e.banda,1);
    cerca(lectura(240,128,{g:10}).pixel,e.pixel/2);
    cerca(lectura(240,64,{t:e.t}).g,10);
    const f=franjas(32,24,4);
    assert.equal(f.aparente,8);
    f.muestras.forEach((v,i)=>cerca(v,f.interpolada[i*4]));
    assert.equal(franjas(128,24,1).aparente,24);
});
test("Los diez modelos rechazan entradas no físicas o incompatibles",()=>{
    for (const fn of [
        ()=>fft([1,2,3],[0,0,0]), ()=>espectro({...fid,fa:512}), ()=>recuperar(1,0),
        ()=>nutacion(-1,1), ()=>senal(100,120,100,10,1), ()=>codificar({g:NaN},0,10),
        ()=>reconstruir({radio:-1,tipo:0,modo:0}), ()=>valorB(10,30,20), ()=>precesion(0,1,1),
        ()=>corte(0,1000,0), ()=>lectura(240,64,{g:10,t:1}), ()=>franjas(64,20,0)
    ]) assert.throws(fn,RangeError);
});
