import test from "node:test";
import assert from "node:assert/strict";
import { transito } from "../static/fisicarm/js/fisica/transito.js";
import { ajuste as t1 } from "../static/fisicarm/js/fisica/ajustet1.js";
import { ajuste as t2 } from "../static/fisicarm/js/fisica/ajustet2.js";
import { mezcla, espectros } from "../static/fisicarm/js/fisica/parcial.js";
import { epg } from "../static/fisicarm/js/fisica/epg.js";
import { dki } from "../static/fisicarm/js/fisica/curtosis.js";
import { ivim } from "../static/fisicarm/js/fisica/ivim.js";
import { campoEsfera, blooming } from "../static/fisicarm/js/fisica/blooming.js";
import { tasa, dsc } from "../static/fisicarm/js/fisica/dsc.js";
import { arterial, convolucion } from "../static/fisicarm/js/fisica/arterial.js";
import { vfa } from "../static/fisicarm/js/fisica/vfa.js";
import { alinear } from "../static/fisicarm/js/fisica/deriva.js";

function cerca(a,b,tol=1e-10){
    assert.ok(Number.isFinite(a)&&Math.abs(a-b)<tol,a+" difiere de "+b);
}

test("E22 · volumen central, minutos a segundos y residuo a un MTT",()=>{
    const e=transito(50,4,4.8);
    cerca(e.mtt,4.8); cerca(e.pasado,4); cerca(e.fraccion,1/Math.E);
    cerca(transito(100,4,0).mtt,2.4);
});
test("E23 · el ajuste ideal recupera T1 con signo y en magnitud",()=>{
    for(const modo of [0,1]){
        const e=t1({real:1000,candidato:1000,ruido:0,modo});
        assert.equal(e.mejor,1000); cerca(e.ecm,0);
        cerca(e.medidas[0][1],(modo?-1:1)*(1-2*Math.exp(-.1)));
        assert.equal(e.medidas.length,6);
    }
});
test("E24 · mínimo monoexponencial y medidas fijas al mover el candidato",()=>{
    const e=t2({real:80,candidato:80,ruido:0});
    cerca(e.mejor,80); cerca(e.ecm,0); cerca(e.curva(80),1/Math.E);
    const otro=t2({real:80,candidato:150,ruido:0});
    assert.ok(otro.ecm>0); assert.deepEqual(e.medidas,otro.medidas);
    assert.ok(t2({real:80,candidato:80,ruido:.05}).ecm>0);
});
test("E25 · extremos puros, frontera y mezcla lineal para todo el espectro",()=>{
    cerca(mezcla(-20,40).a,1); cerca(mezcla(20,40).b,1); cerca(mezcla(0,20).a,.5);
    for(let f=-100;f<=100;f++) cerca(espectros(f,8,.7).total,.7*espectros(f,8,1).total+.3*espectros(f,8,0).total);
});

// Referencia independiente. En vez de estados de Fourier se rotan 256 vectores
// cartesianos con fases uniformes, una por isocromato y por intervalo entre pulsos.
function bloch({inicio,fin,esp,t1,t2,n}){
    const salida=Array(n).fill(0);
    for(let j=0;j<256;j++){
        let x=1,y=0,z=0;
        const fase=2*Math.PI*j/256;
        const intervalo=()=>{
            const E=Math.exp(-esp/(2*t2));
            [x,y]=[E*(x*Math.cos(fase)-y*Math.sin(fase)),E*(x*Math.sin(fase)+y*Math.cos(fase))];
            z=1+(z-1)*Math.exp(-esp/(2*t1));
        };
        for(let i=0;i<n;i++){
            intervalo();
            const a=(inicio+(fin-inicio)*i/(n-1))*Math.PI/180;
            [y,z]=[y*Math.cos(a)-z*Math.sin(a),z*Math.cos(a)+y*Math.sin(a)];
            intervalo();
            salida[i]+=x/256;
        }
    }
    return salida.map(Math.abs);
}
const tren={inicio:180,fin:180,esp:10,t1:1000,t2:80,n:16};
test("E26 · 180° sigue T2, el primer eco a 90° tiene media amplitud",()=>{
    epg(tren).forEach((e,i)=>{cerca(e.eco,Math.exp(-(i+1)/8));cerca(e.almacenada,0);});
    cerca(epg({...tren,inicio:90})[0].eco,.5*Math.exp(-1/8));
});
test("E26 · 16 ecos EPG contra rotaciones directas de Bloch",()=>{
    for(const [inicio,fin] of [[90,90],[70,160],[120,45],[180,180]]){
        const p={...tren,inicio,fin},ref=bloch(p);
        epg(p).forEach((e,i)=>cerca(e.eco,ref[i]));
    }
});
test("E27 · límite gaussiano y corte antes de la rama creciente",()=>{
    cerca(dki(1000,1,0).senal,Math.exp(-1));
    cerca(dki(1000,1,1).senal,Math.exp(-5/6));
    cerca(dki(2000,1,1.5).senal,Math.exp(-1));
    assert.equal(dki(2001,1,1.5).senal,null);
});
test("E28 · fracciones extremas y conservación de la señal basal",()=>{
    cerca(ivim(0,.8,20,.17).total,1);
    cerca(ivim(1000,.8,20,0).total,Math.exp(-.8));
    cerca(ivim(100,.8,20,1).total,Math.exp(-2));
});
test("E29 · campo dipolar exterior en ambos ejes y caída cúbica",()=>{
    cerca(campoEsfera(0,3,3,1),2); cerca(campoEsfera(3,0,3,1),-1);
    cerca(campoEsfera(0,6,3,1),.25); cerca(campoEsfera(Math.sqrt(2)*3,3,3,1),0);
    assert.equal(campoEsfera(0,0,3,1),null);
});
test("E29 · inversión de susceptibilidad y extensión aparente a geometría fija",()=>{
    const p={te:40,b0:3,chi:.8,umbral:.75}, e=blooming(p);
    const opuesto=blooming({...p,chi:-.8});
    assert.ok(e.area>blooming({...p,te:5}).area);
    e.magnitud.forEach((v,i)=>{
        cerca(v,opuesto.magnitud[i]);
        if(e.fase[i]!==null) cerca(e.fase[i],-opuesto.fase[i]);
    });
    const plano=blooming({...p,chi:0});
    assert.deepEqual(plano.magnitud,blooming({...p,te:0}).magnitud);
});
const bolo={te:30,llegada:8,pico:5,altura:25};
test("E30 · invertir la señal y calcular el área para distintos TE",()=>{
    const e=dsc(bolo);
    cerca(e.tasas[130][1],25); cerca(e.senal[130][1],Math.exp(-.75));
    cerca(e.area,dsc({...bolo,te:60}).area);
    cerca(dsc({...bolo,altura:0}).area,0); cerca(tasa(1,30),0);
});
const aif={impulso:1,retraso:0,disp:0,mtt:5,flujo:50};
test("E31 · impulso normalizado, convolución causal, retraso y dispersión",()=>{
    assert.deepEqual(convolucion([2,0,0],[1,.5,.2],.5),[1,.5,.2]);
    const e=arterial(aif);
    e.tejido.forEach((v,i)=>cerca(v,50/60*Math.exp(-i*.25/5)));
    const tarde=arterial({...aif,retraso:2});
    cerca(tarde.tejido[7],0); cerca(tarde.tejido[8],50/60);
    const dispersa=arterial({...aif,disp:2});
    cerca(dispersa.local.reduce((s,v)=>s+v,0)*.25,1);
    assert.ok(Math.max(...dispersa.tejido)<50/60);
});
const angulos={a:4,b:18,tr:15,t1:1000,escala:1,corregir:0};
test("E32 · pendiente ideal, corrección de B₁ y ángulos iguales",()=>{
    cerca(vfa(angulos).estimado,1000,1e-7);
    for(const escala of [.65,.8,1.2,1.35]){
        assert.ok(Math.abs(vfa({...angulos,escala}).estimado-1000)>10);
        cerca(vfa({...angulos,escala,corregir:1}).estimado,1000,1e-7);
    }
    assert.equal(vfa({...angulos,b:4}).estimado,null);
});
test("E33 · corrección compleja por repetición y recuperación de la FFT",()=>{
    const p={hz:16,grados:120,n:12,correccion:3};
    const e=alinear(p);
    cerca(e.error,0); assert.ok(e.picos[1]<e.picos[0]);
    e.espectros[2].forEach((v,i)=>cerca(v[1],e.espectros[0][i][1]));
    for(const correccion of [0,1,2]) assert.ok(alinear({...p,correccion}).error>.001);
    cerca(alinear({...p,hz:0,grados:0,correccion:0}).error,0);
});
test("E22–E33 · entradas inválidas y singularidades",()=>{
    for(const fn of [
        ()=>transito(0,4,2),()=>t1({real:0}),()=>t2({real:80,candidato:-1}),
        ()=>mezcla(0,0),()=>epg({...tren,t1:0}),()=>dki(1000,1,-1),()=>ivim(0,1,.5,.1),
        ()=>blooming({te:-1}),()=>tasa(0,30),()=>tasa(1,0),()=>arterial({...aif,mtt:0}),
        ()=>vfa({...angulos,a:0}),()=>alinear({hz:10,grados:120,n:1,correccion:3})
    ]) assert.throws(fn,RangeError);
});
