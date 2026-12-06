const states=Object.freeze({
  victory:Object.freeze({id:'victory',label:'胜利',file:'assets/ui/spring-festival-v2/results/victory.png'}),
  draw:Object.freeze({id:'draw',label:'平局',file:'assets/ui/spring-festival-v2/results/draw.png'}),
  defeat:Object.freeze({id:'defeat',label:'再接再厉',file:'assets/ui/spring-festival-v2/results/defeat.png'})
});

export const SPRING_RESULT_MOTION = Object.freeze(Object.fromEntries(Object.keys(states).map(id =>
  [id, `assets/ui/spring-result-crest-motion-v1/${id}-preview.apng`])));

// The authoritative winner selects the artwork; pending/invalid outcomes are not losses.
export function resultPresentation(winnerTeam,playerTeam){
  if(!['red','blue'].includes(playerTeam))return null;
  if(winnerTeam==='draw')return states.draw;
  if(!['red','blue'].includes(winnerTeam))return null;
  return states[winnerTeam===playerTeam?'victory':'defeat'];
}
