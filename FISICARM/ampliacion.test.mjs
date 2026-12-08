import test from "node:test";
import assert from "node:assert/strict";
import { adquirir } from "../static/fisicarm/js/fisica/cartesiana.js";
import { pixel } from "../static/fisicarm/js/fisica/pixel.js";
import { tren } from "../static/fisicarm/js/fisica/turbo.js";
import { gradienteEco } from "../static/fisicarm/js/fisica/gre.js";
import { estacionario, excitaciones } from "../static/fisicarm/js/fisica/ernst.js";
import { saturar } from "../static/fisicarm/js/fisica/saturacion.js";
import { mezclar } from "../static/fisicarm/js/fisica/oposicion.js";
import { desplazamientos } from "../static/fisicarm/js/fisica/dispersion.js";
import { tensor } from "../static/fisicarm/js/fisica/tensor.js";
import { campoLocal } from "../static/fisicarm/js/fisica/campo.js";

function cerca(a,b,tol=1e-10) {
    assert.ok(Math.abs(a-b)<tol, a+" difiere de "+b);
}

const matriz={ny:260,nz:160,tr:6,volumen:1,linea:260};
test("E12 · 260 × 160 líneas y cambio de partición sin contar dos veces el borde",()=>{
    const e=adquirir(matriz);
    assert.equal(e.total,41600);
    cerca(e.segundos,249.6);
    cerca(adquirir({...matriz,nz:80}).segundos,e.segundos/2);
    cerca(adquirir({...matriz,volumen:0}).segundos,1.56);
    assert.equal(e.fila,260);
    assert.equal(adquirir({...matriz,linea:261}).fila,1);
    assert.equal(adquirir({...matriz,linea:0}).muestras,0);
});
test("E13 · la componente constante es la media y la inversa recupera cada píxel",()=>{
    const media=pixel(0,0,1).original.reduce((a,b)=>a+b)/64;
    for(let i=0;i<64;i++){
        const x=i%8,y=Math.floor(i/8),e=pixel(x,y,64);
        cerca(pixel(x,y,1).real,media);
        cerca(e.real,e.original[i]);
        cerca(e.imag,0);
        assert.equal(e.camino.length,65);
    }
});
const turbo={factor:8,central:4,esp:10,t2:80};
test("E14 · un eco por TR equivale a una referencia de TE uniforme",()=>{
    const e=tren({...turbo,factor:1,central:1});
    assert.equal(e.trenes,128);
    e.salida.forEach((v,i)=>cerca(v,e.referencia[i]));
});
test("E14 · el centro de k y el reparto de líneas respetan la longitud del tren",()=>{
    for(const factor of [2,4,8,16,32]) for(const central of [1,factor/2,factor]){
        const e=tren({...turbo,factor,central});
        assert.equal(e.te,10*central);
        assert.equal(e.ecos[0],central);
        for(let i=1;i<=factor;i++) assert.equal(e.ecos.filter(v=>v===i).length,128/factor);
        assert.ok(e.salida.some((v,i)=>Math.abs(v-e.referencia[i])>.001));
    }
});
const gre={previo:10,d:2,g:10,dur:4,df:50};
test("E15 · el área se anula y se conservan 72 grados de fase común",()=>{
    const e=gradienteEco(gre,4);
    cerca(e.te,4); cerca(e.k,0); cerca(e.magnitud,1); cerca(e.fase,72);
    cerca(gradienteEco(gre,2).k,-851.6);
    assert.equal(gradienteEco({...gre,g:2},6).te,null);
    cerca(gradienteEco({...gre,g:5},6).te,6);
});
test("E16 · máximo numérico y convergencia al límite de Ernst",()=>{
    const e=estacionario(20,900,35);
    const s=excitaciones(20,900,35,1000);
    cerca(s[0],Math.sin(35*Math.PI/180));
    cerca(s.at(-1),e.limite);
    let mejor=0,max=-1;
    for(let i=0;i<=9000;i++){
        const v=estacionario(20,900,i/100).limite;
        if(v>max){mejor=i/100;max=v;}
    }
    cerca(mejor,e.ernst,.0051);
});
const chess={b0:1.5,centro:-223.5,ancho:120,local:0,espera:0,t1:300};
test("E17 · selectividad, desplazamiento conjunto y recuperación en T1",()=>{
    const e=saturar(chess);
    cerca(e.grasa,-223.545); cerca(e.mzAgua,1); cerca(e.mzGrasa,0);
    cerca(saturar({...chess,local:120}).mzGrasa,1);
    cerca(saturar({...chess,local:120,centro:-103.5}).mzGrasa,0);
    cerca(saturar({...chess,espera:300}).mzGrasa,1-1/Math.E);
});
test("E18 · oposición, suma y dependencia inversa del periodo con B₀",()=>{
    const {periodo}=mezclar(1.5,0,.5);
    cerca(mezclar(3,0,.5).periodo,periodo/2);
    cerca(mezclar(1.5,periodo/2,.5).magnitud,0);
    cerca(mezclar(1.5,periodo/2,.2).magnitud,.6);
    cerca(mezclar(1.5,periodo,.2).magnitud,1);
});
test("E19 · el movimiento común solo rota y nueve fases equiespaciadas se cancelan",()=>{
    const e=desplazamientos(40,20,5,0);
    cerca(e.magnitud,1); cerca(e.fase,61.3152);
    const uniforme=desplazamientos(40,20,5,2*Math.PI/(9*e.radPorMicra));
    cerca(uniforme.magnitud,0);
    assert.equal(uniforme.fase,null);
    cerca(desplazamientos(0,20,5,3).magnitud,1);
});
test("E20 · tensor isotrópico y cambio de dirección para un tensor axial",()=>{
    for(let i=0;i<=180;i+=5){
        const e=tensor(.8,.8,1000,i);
        cerca(e.fa,0); cerca(e.senal,Math.exp(-.8));
    }
    cerca(tensor(1.7,.4,1000,90).adc,.4);
    cerca(tensor(1.7,.4,1000,45).adc,1.05);
    cerca(tensor(1.7,.4,0,0).senal,1);
    cerca(tensor(1.7,.4,1000,180).senal,Math.exp(-1.7));
});
test("E21 · fase sin envolver, argumento de la suma y dispersión",()=>{
    const e=campoLocal(1,0,20);
    cerca(e.grados,306.576); cerca(e.fase,-53.424); cerca(e.magnitud,1);
    cerca(campoLocal(0,.3,20).magnitud,campoLocal(1,.3,20).magnitud);
    assert.ok(campoLocal(0,.3,20).magnitud<1);
    cerca(campoLocal(-1,.5,0).magnitud,1);
});
test("Los diez modelos rechazan entradas incompatibles o no finitas",()=>{
    for(const fn of [
        ()=>adquirir({...matriz,linea:41601}),()=>pixel(0,8,1),()=>tren({...turbo,central:9}),
        ()=>gradienteEco({...gre,g:0},1),()=>estacionario(0,900,35),()=>saturar({...chess,ancho:-1}),
        ()=>mezclar(1.5,2,1.5),()=>desplazamientos(10,20,NaN,0),()=>tensor(1,0,1000,0),()=>campoLocal(0,-1,2)
    ]) assert.throws(fn,RangeError);
});
