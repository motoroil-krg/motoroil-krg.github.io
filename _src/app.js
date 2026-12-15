(function(){
  var d=document, w=window; d.documentElement.classList.add('js');
  var reduce=w.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Автообновление: если на сайте вышла новая версия, страница перезагрузится сама
  (function(){
    var m=d.querySelector('meta[name=build]');if(!m||!w.fetch)return;var cur=m.content,busy=0;try{var q=new URL(location.href);if(q.searchParams.get('v')===cur){q.searchParams.delete('v');history.replaceState(null,'',q.toString())}}catch(e){}
    function check(){if(busy||d.hidden)return;busy=1;
      fetch('/version.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.ok?r.json():null}).then(function(j){busy=0;
        if(!j||!j.v||j.v===cur)return;var k='mo-rl-'+j.v;try{if(sessionStorage.getItem(k))return;sessionStorage.setItem(k,1)}catch(e){}
        var u=new URL(location.href);u.searchParams.set('v',j.v);location.replace(u.toString());
      }).catch(function(){busy=0});}
    setTimeout(check,1500);d.addEventListener('visibilitychange',check);w.addEventListener('pageshow',function(e){if(e.persisted)check()});setInterval(check,180000);
  })();

  // Статус «открыто/закрыто» по времени Караганды (UTC+5)
  var st=d.getElementById('status');
  if(st){
    var now=new Date(), k=new Date(now.getTime()+now.getTimezoneOffset()*60000+5*3600000);
    var day=k.getDay(), m=k.getHours()*60+k.getMinutes(), o=day===0?[600,1140]:[540,1200];
    var isOpen=m>=o[0]&&m<o[1], close=day===0?'19:00':'20:00';
    var next=(day===6&&m>=o[1])||(day===0&&m<o[0])?'10:00':'9:00';
    st.querySelector('.dot').classList.toggle('off',!isOpen);
    st.querySelector('span').textContent='Главная 67/8: '+(isOpen?('открыто до '+close):('закрыто, откроемся в '+next));
  }

  // Появление блоков
  var els=d.querySelectorAll('.rv');
  if('IntersectionObserver' in w && !reduce){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}})},{threshold:.12});
    els.forEach(function(el){io.observe(el)});
  } else els.forEach(function(el){el.classList.add('in')});

  // Прокрутка: общий прогресс + «липкие» секции с крупным текстом
  var kin=d.querySelectorAll('.kinetic'), scrollP=0;
  function onScroll(){
    var h=d.documentElement.scrollHeight-innerHeight; scrollP=h>0?scrollY/h:0;
    d.documentElement.style.setProperty('--sp',scrollP.toFixed(4));
    d.documentElement.classList.toggle('past-hero',scrollY>innerHeight*.6);
    kin.forEach(function(s){
      var r=s.getBoundingClientRect(), total=s.offsetHeight-innerHeight, p=Math.min(Math.max(-r.top/total,0),1);
      var words=s.querySelectorAll('.kw'), n=words.length;
      words.forEach(function(wd,i){var a=Math.min(Math.max((p*n)-i,0),1); wd.style.setProperty('--a',a.toFixed(3)); wd.classList.toggle('on',a>.5&&a<1||i===Math.min(Math.floor(p*n),n-1));});
      var bar=s.querySelector('.kbar'); if(bar) bar.style.transform='scaleX('+p.toFixed(3)+')';
    });
  }
  addEventListener('scroll',onScroll,{passive:true}); addEventListener('resize',onScroll); onScroll();

  // WebGL: жидкие капли масла (raymarching), реагируют на скролл и курсор
  var c=d.getElementById('gl'); if(!c||reduce) return;
  var gl=c.getContext('webgl',{alpha:true,premultipliedAlpha:false,antialias:false}); if(!gl){c.remove();return;}
  var vs='attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  var fs=[
  'precision highp float;uniform vec2 R,C;uniform float T,S;uniform vec2 M;',
  'float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}',
  'mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}',
  'float map(vec3 p){',
  ' p.xz*=rot(T*.15+S*3.);p.xy*=rot(S*1.5);',
  ' float sp=1.+S*2.;',
  ' vec3 a=vec3(sin(T*.7)*.5,cos(T*.5)*.35-S*.3,0.);',
  ' vec3 b=vec3(cos(T*.6+1.)*.75*sp*.6,sin(T*.8)*.55,sin(T*.4)*.4);',
  ' vec3 c=vec3(sin(T*.5+2.)*.55,-.65+sin(T*.9)*.25,cos(T*.6)*.45*sp*.5);',
  ' vec3 e=vec3(0.,.9+sin(T*1.1)*.15,0.);',
  ' float d=length(p-a)-.62;',
  ' d=smin(d,length(p-b)-.42,.55);d=smin(d,length(p-c)-.38,.55);d=smin(d,length(p-e)-.24,.5);',
  ' d+=.025*sin(p.x*7.+T*1.3)*sin(p.y*6.-T)*sin(p.z*5.+T*.7);',
  ' return d;}',
  'vec3 nor(vec3 p){vec2 e=vec2(.002,0);return normalize(vec3(map(p+e.xyy)-map(p-e.xyy),map(p+e.yxy)-map(p-e.yxy),map(p+e.yyx)-map(p-e.yyx)));}',
  'void main(){',
  ' vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;',
  ' uv-=C;uv+=M*.04;',
  ' float zoom=R.x>R.y*1.1?1.:1.75;',
  ' vec3 ro=vec3(0,0,5.4*zoom),rd=normalize(vec3(uv,-1.75));',
  ' float t=0.,dm=9.;vec3 col=vec3(0);float al=0.;',
  ' for(int i=0;i<90;i++){vec3 p=ro+rd*t;float h=map(p);dm=min(dm,h);if(h<.0015||t>10.)break;t+=h*.85;}',
  ' if(t<10.){vec3 p=ro+rd*t,n=nor(p);',
  '  float fr=pow(1.-max(dot(n,-rd),0.),3.);',
  '  vec3 l1=normalize(vec3(.8,.7,.6)),l2=normalize(vec3(-.9,-.2,.4));',
  '  vec3 rf=reflect(rd,n);',
  '  vec3 env=mix(vec3(.02,.12,.06),vec3(1.,.78,.15),smoothstep(-.2,.9,rf.y));env=mix(env,vec3(.1,.9,.45),smoothstep(.3,1.,-rf.x)*.7);',
  '  vec3 base=vec3(.07,.035,.005);',
  '  float s1=pow(max(dot(rf,l1),0.),60.),s2=pow(max(dot(rf,l2),0.),30.);',
  '  float sss=pow(max(dot(n,l1)*.5+.5,0.),2.);',
  '  col=base+vec3(.55,.32,.03)*sss*.35+env*fr*1.1+vec3(1.,.9,.6)*s1*1.4+vec3(.1,1.,.5)*s2*.9;',
  '  al=1.;}',
  ' float glow=exp(-dm*5.)*.55;col+=vec3(.1,.9,.45)*glow*(1.-al)*.6+vec3(1.,.8,.2)*glow*(1.-al)*.25;al=max(al,glow*.8);',
  ' gl_FragColor=vec4(col,al);}'
  ].join('\n');
  function sh(t,s){var o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){console.warn(gl.getShaderInfoLog(o));return null;}return o;}
  var v=sh(gl.VERTEX_SHADER,vs),f=sh(gl.FRAGMENT_SHADER,fs); if(!v||!f){c.remove();return;}
  var pr=gl.createProgram();gl.attachShader(pr,v);gl.attachShader(pr,f);gl.linkProgram(pr);gl.useProgram(pr);
  var b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  var loc=gl.getAttribLocation(pr,'p');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
  var uR=gl.getUniformLocation(pr,'R'),uT=gl.getUniformLocation(pr,'T'),uS=gl.getUniformLocation(pr,'S'),uM=gl.getUniformLocation(pr,'M'),uC=gl.getUniformLocation(pr,'C');var orbit=d.querySelector('.orbit'),cx=0,cy=0;if(!orbit)d.documentElement.classList.add('inner');
  var mobile=innerWidth<900, q=mobile?.55:Math.min(devicePixelRatio||1,1.25), mx=0,my=0,tx=0,ty=0,sS=0;
  function size(){c.width=Math.round(innerWidth*q);c.height=Math.round(innerHeight*q);gl.viewport(0,0,c.width,c.height);}
  size();addEventListener('resize',size);
  addEventListener('pointermove',function(e){tx=(e.clientX/innerWidth-.5)*2;ty=-(e.clientY/innerHeight-.5)*2;},{passive:true});
  var t0=performance.now(), slow=0, last=t0;
  function frame(now){requestAnimationFrame(frame); if(d.hidden) return;
    var dt=now-last; last=now; if(dt>45) slow++; else slow=Math.max(0,slow-1);
    if(slow>40&&q>.4){q*=.8;size();slow=0;}
    mx+=(tx-mx)*.05;my+=(ty-my)*.05;sS+=(scrollP-sS)*.08;
    gl.uniform2f(uR,c.width,c.height);gl.uniform1f(uT,(now-t0)/1000);gl.uniform1f(uS,sS);var wide=innerWidth>innerHeight*1.1,tcx=wide?.42:0,tcy=0;
    if(orbit){var r=orbit.getBoundingClientRect();tcx=(r.left+r.width/2-innerWidth/2)/innerHeight;tcy=Math.max(Math.min(-(r.top+r.height/2-innerHeight/2)/innerHeight,.45),-.6);if(r.bottom<innerHeight*.3){tcx=wide?Math.sin(sS*7.)*.45:0;tcy=0;}}
    else if(wide){tcx=Math.sin(sS*7.+1.)*.45;}
    cx+=(tcx-cx)*.06;cy+=(tcy-cy)*.06;gl.uniform2f(uC,cx,cy);gl.uniform2f(uM,mx,my);
    gl.drawArrays(gl.TRIANGLES,0,3);
  }
  requestAnimationFrame(frame);
})();
