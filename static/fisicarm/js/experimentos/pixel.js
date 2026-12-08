import { montar, dibujo, vista, num } from "./panel.js";
import { pixel } from "../fisica/pixel.js";

montar("pixel",{
    controles:{x:["Columna x","",0,7,1,2],y:["Fila y","",0,7,1,3],n:["Contribuciones","",1,64,1,12]},
    animar:"n",acciones:{"Solo centro":()=>({n:1}),"Siguiente muestra":p=>({n:p.n+1}),
        "Suma completa":()=>({n:64}),"Píxel oscuro":()=>({x:0,y:0})},
    reto:"Deja solo el centro y cambia de píxel. Completa la suma y observa cómo se recupera la intensidad original de cada posición.",
    modelo:["Matriz de 8 × 8 con índices desde cero. Una FFT 2D genera las 64 muestras. La inversa añade K(u,v) · exp[i2π(ux + vy)/8] / 64 por orden de distancia al centro.",
        "Cada tramo del camino complejo representa un sumando. El centro aporta la media de toda la imagen. Si falta el conjugado de una frecuencia, la suma parcial puede ser compleja. Con las 64 contribuciones se recupera el valor real del píxel."],
    calcular({x,y,n}){
        const e=pixel(x,y,n), indice=y*8+x;
        const s=dibujo(300,220,"Imagen con píxel seleccionado");
        e.original.forEach((v,i)=>{
            const gris=Math.round(255*v);
            s.trazar("rect",{x:50+i%8*25,y:10+Math.floor(i/8)*25,width:25,height:25,
                fill:"rgb("+gris+","+gris+","+gris+")",stroke:"#71859a","stroke-width":.6});
        });
        s.trazar("rect",{x:50+x*25,y:10+y*25,width:25,height:25,stroke:"#ff8200","stroke-width":4,fill:"none"});
        const d=dibujo(300,220,"Camino de la suma compleja");
        // Ajustar ambos ejes con una misma escala conserva los ángulos de las contribuciones.
        const reales=e.camino.map(([a])=>a), minimo=Math.min(...reales);
        const escala=Math.min(240/(Math.max(...reales)-minimo),85/Math.max(...e.camino.map(([,b])=>Math.abs(b))));
        const origen=24-minimo*escala;
        const puntos=e.camino.map(([a,b])=>[origen+a*escala,110-b*escala]);
        d.trazar("line",{x1:8,x2:292,y1:110,y2:110});
        d.trazar("line",{x1:origen,x2:origen,y1:10,y2:210});
        d.trazar("text",{x:270,y:130},"Re");
        d.trazar("text",{x:origen+5,y:18},"Im");
        d.trazar("polyline",{points:puntos.join(" "),color:"#006c68"});
        d.trazar("polyline",{points:puntos.slice(-2).join(" "),color:"#bf5410"});
        d.trazar("circle",{cx:puntos[n][0],cy:puntos[n][1],r:5,color:"#bf5410"});
        const bin=i=>i>=4?i-8:i;
        return {datos:[["Parte real",num(e.real,4)],["Imaginaria",num(e.imag,4)],["Valor original",num(e.original[indice],2)]],
            vistas:[vista("Imagen de partida",s,"Píxel ("+x+", "+y+")"),vista("Suma en el plano complejo",d,"Último sumando en naranja")],
            pista:"Muestra "+n+" de 64 · (kx, ky) = ("+bin(e.actual.u)+", "+bin(e.actual.v)+") · Magnitud parcial "+num(Math.hypot(e.real,e.imag),4)+". Escala automática."};
    }
});
