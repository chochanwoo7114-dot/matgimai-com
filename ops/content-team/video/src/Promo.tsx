import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Sequence} from 'remotion';
const F = "'Noto Sans CJK KR','Noto Sans KR',sans-serif";
type S = {k:string;n:number;ko:string;en:string;color:string;hook:string;desc:string;free:string;url:string;inv:boolean};
const In: React.FC<{children: React.ReactNode; d?: number; y?: number}> = ({children, d = 0, y = 40}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const p = spring({frame: f - d, fps, config: {damping: 200}});
  return <div style={{opacity: p, transform: `translateY(${(1 - p) * y}px)`}}>{children}</div>;
};
export const Promo: React.FC<{s: S}> = ({s}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const pop = spring({frame: f, fps, config: {damping: 12}});
  const bar = interpolate(f, [0, 360], [0, 100]);
  return (
    <AbsoluteFill style={{background: `linear-gradient(160deg, ${s.color} 0%, #0B1220 78%)`, fontFamily: F, color: '#fff'}}>
      <div style={{position:'absolute',top:70,left:80,right:80,display:'flex',justifyContent:'space-between',fontSize:34,fontWeight:700,opacity:.85}}>
        <span>GIP FAMILY</span><span>{String(s.n).padStart(2,'0')} / 24</span></div>
      <Sequence durationInFrames={95}>
        <AbsoluteFill style={{alignItems:'center',justifyContent:'center'}}>
          <div style={{transform:`scale(${pop})`,background:'#fff',borderRadius:80,padding:30,boxShadow:'0 30px 80px rgba(0,0,0,.35)'}}>
            <Img src={staticFile(`${s.k}.png`)} style={{width:300,height:300,display:'block'}} /></div>
          <In d={12}><div style={{fontSize:110,fontWeight:900,marginTop:60,textAlign:'center'}}>{s.ko}</div></In>
          {s.en!==s.ko && <In d={20}><div style={{fontSize:40,letterSpacing:8,opacity:.8,textAlign:"center",marginTop:10}}>{s.en}</div></In>}
        </AbsoluteFill>
      </Sequence>
      <Sequence from={95} durationInFrames={95}>
        <AbsoluteFill style={{justifyContent:'center',padding:'0 90px'}}>
          <In><div style={{fontSize:44,fontWeight:700,color:'#FDE68A',marginBottom:30}}>{s.ko}</div></In>
          <In d={6}><div style={{fontSize:92,fontWeight:900,lineHeight:1.25,wordBreak:'keep-all'}}>{s.hook}</div></In>
        </AbsoluteFill>
      </Sequence>
      <Sequence from={190} durationInFrames={85}>
        <AbsoluteFill style={{justifyContent:'center',padding:'0 90px'}}>
          <In><div style={{fontSize:56,fontWeight:500,lineHeight:1.5,wordBreak:'keep-all',opacity:.95}}>{s.desc}</div></In>
          <In d={14}><div style={{marginTop:60,display:'inline-block',background:'#FDE68A',color:'#111',borderRadius:999,padding:'26px 46px',fontSize:50,fontWeight:900}}>먼저 해 보기 → {s.free}</div></In>
        </AbsoluteFill>
      </Sequence>
      <Sequence from={275}>
        <AbsoluteFill style={{alignItems:'center',justifyContent:'center',padding:'0 80px',textAlign:'center'}}>
          <In><Img src={staticFile(`${s.k}.png`)} style={{width:180,height:180,borderRadius:44,background:'#fff'}} /></In>
          <In d={6}><div style={{fontSize:84,fontWeight:900,marginTop:40}}>{s.ko}</div></In>
          <In d={12}><div style={{fontSize:s.url.length>26?38:54,fontWeight:700,marginTop:30,background:'rgba(255,255,255,.12)',borderRadius:24,padding:'22px 36px',wordBreak:'break-all'}}>{s.url}</div></In>
          {s.inv && <In d={16}><div style={{fontSize:30,marginTop:30,opacity:.75}}>교육·정보 목적이며 투자 권유가 아닙니다</div></In>}
          <In d={20}><div style={{fontSize:34,marginTop:50,opacity:.85}}>더 자세한 기사는 thedailymoney.com에서 확인</div></In>
        </AbsoluteFill>
      </Sequence>
      <div style={{position:'absolute',left:0,bottom:0,height:14,width:`${bar}%`,background:'#FDE68A'}} />
    </AbsoluteFill>
  );
};
