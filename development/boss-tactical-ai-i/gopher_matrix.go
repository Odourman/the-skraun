// Controller-only Gopher2600 replay. The linked upstream emulator is unmodified.
package main
import (
 "bufio"; "fmt"; "os"; "encoding/json"; "strconv"
 "github.com/jetsetilly/gopher2600/cartridgeloader"
 "github.com/jetsetilly/gopher2600/debugger/govern"
 "github.com/jetsetilly/gopher2600/environment"
 "github.com/jetsetilly/gopher2600/hardware"
 "github.com/jetsetilly/gopher2600/hardware/riot/ports"
 "github.com/jetsetilly/gopher2600/hardware/riot/ports/plugging"
 "github.com/jetsetilly/gopher2600/hardware/television"
 "github.com/jetsetilly/gopher2600/hardware/television/frameinfo"
)
type sink struct { v *hardware.VCS; w *bufio.Writer; tape []byte; n int }
func (s *sink) NewFrame(f frameinfo.Current) error {
 if s.n>=len(s.tape){return nil}
 _,e:=fmt.Fprintf(s.w,"%d\t%d\t%d\t%02x\t%x\n",s.n,f.FrameNum,f.TotalScanlines,s.tape[s.n],s.v.Mem.RAM.RAM)
 s.n++
 return e
}
func must(e error){if e!=nil {panic(e)}}
func abs(a int)int {if a<0{return -a};return a}
func vmax(a,b int)int {if a>b{return a};return b}
func steer(a []uint8)byte {
 lev:=int(a[2]); if lev<1||lev>3||a[0x35]!=1||a[0x2c]==0||a[0x34]>0{return 0}
 px,py,kx,ky:=int(a[0]),int(a[1]),int(a[0x50]),int(a[0x51])
 dx,dy:=px-kx,py-ky; w,st,rest,hp,face:=a[0x52],a[0x53],a[0x54],a[0x55],a[0x56]
 r:=[4]int{0,12,17,28}[lev]
 kick:=[4]int{0,12,16,23}[lev]
 width:=[4]int{0,4,8,16}[lev];height:=[4]int{0,6,12,18}[lev]
 can:=a[6]&64==0&&a[0x1e]==0&&a[0x1f]&128==0
 best:=-1e9;wx,wy:=0,0
 for h:=-1;h<=1;h++ {for v:=-1;v<=1;v++ {
  x,y:=px+3*h,py+3*v
  if x<12||x>147||y<26||y>153{continue}
  solid:=false
  for o:=0x40;o<0x50;o+=4 {
   l,rr,t,b:=int(a[o]),int(a[o+1]),int(a[o+2]),int(a[o+3])
   if x+width>=l&&x-width<rr&&y+height>=t&&y-height<b{solid=true;break}
  }
  if solid{continue}
  xx,yy:=x-kx,y-ky; dist:=float64(abs(xx))+float64(abs(yy))*2/3
  goal:=r+4;if can||a[0x1e]==0{goal=r-1}
  ty:=-3;if dy>=0{ty=3}
  gap:=dist-float64(goal);if gap<0{gap=-gap}
  raw:=-gap-.35*float64(abs(yy-ty))
  forward:=(xx>=0&&face&8==0)||(xx<=0&&face&8!=0)
  if (w!=0||st!=0)&&forward&&abs(xx)<kick&&abs(yy)<[4]int{0,8,11,14}[lev]{raw-=100}
  if (w!=0||st!=0)&&forward&&abs(xx)<kick+4{raw+=.8*float64(abs(yy))}
  if x==px&&y==py{raw-=.1}
  if raw>best || raw==best&&(h>wx||h==wx&&v>wy){best=raw;wx=h;wy=v}
 }}
 b:=byte(0)
 if wx<0{b|=64}else if wx>0{b|=128}
 if wy<0{b|=16}else if wy>0{b|=32}
 if can&&hp>0&&hp<128&&abs(dx)<=r+1&&abs(dy)<=r&&rest&0xfc!=0x70{b|=1}
 return b
}
func main(){
 if len(os.Args)!=4 {panic("usage: mlreplay ROM TAPE TRACE")}
 tape,e:=os.ReadFile(os.Args[2]);must(e)
 targetStage,e:=strconv.Atoi(os.Getenv("BOSS_STAGE"));must(e)
 var startFight int
 tv,e:=television.NewTelevision("NTSC");must(e)
 tv.SetFPSLimit(false)
 v,e:=hardware.NewVCS(environment.MainEmulation,tv,nil,nil);must(e)
 c,e:=cartridgeloader.NewLoaderFromFilename(os.Args[1],"F6","AUTO",nil);must(e)
 must(v.AttachCartridge(c,nil))
 o,e:=os.Create(os.Args[3]);must(e);defer o.Close()
 w:=bufio.NewWriterSize(o,1<<20);defer w.Flush()
 s:=&sink{v:v,w:w,tape:tape};tv.AddFrameTrigger(s)
 trace,e:=os.Create(os.Args[3]+".bus");must(e);defer trace.Close()
 tw:=bufio.NewWriterSize(trace,1<<20);defer tw.Flush()

 send:=func(port plugging.PortID, ev ports.Event,d ports.EventData)error{
  ok,err:=v.Input.HandleInputEvent(ports.InputEvent{Port:port,Ev:ev,D:d})
  if err!=nil{return err};if !ok{return fmt.Errorf("unhandled %s",ev)};return nil
 }
 must(send(plugging.PortPanel,ports.PanelSetPlayer0Pro,false)) // Default physical B = campaign.
 must(send(plugging.PortPanel,ports.PanelSetPlayer1Pro,os.Getenv("RIGHT_DIFFICULTY_A")=="1"))
 bank:=v.Mem.Cart.GetBank(0x1000).Number
 switches:=map[string]int{}
 addresses:=map[string]int{}
 visited:=map[int]int{}
 minSP:=255
 spInitialized:=false
 instructions:=0
 var last byte=0
 var readAt=map[uint16]int{}
 lastFrame:=-1
 must(v.Run(func()(govern.State,error){
  now:=v.Mem.Cart.GetBank(0x1000).Number
   addr:=v.CPU.LastResult.Address
   if now!=bank {
    switches[fmt.Sprintf("%d>%d",bank,now)]++
    addresses[fmt.Sprintf("%d:%04x>%d",bank,addr,now)]++
    if v.CPU.LastResult.InstructionData!=uint16(0xfff6+now)||v.CPU.LastResult.Defn==nil||(v.CPU.LastResult.Defn.Operator.String()!="bit" && v.CPU.LastResult.Defn.Operator.String()!="lda") {
     return govern.Ending,fmt.Errorf("unexpected bank switch %d:%04x>%d data=%04x def=%v",bank,addr,now,v.CPU.LastResult.InstructionData,v.CPU.LastResult.Defn)
    }
    bank=now
   }
   sp:=int(v.CPU.SP.Value())
   if sp==255{spInitialized=true}
   if spInitialized && sp<minSP{minSP=sp}
   instructions++
   visited[now]++
    if !v.Mem.LastCPUWrite && v.Mem.LastCPUAddressMapped==0x284 && readAt[addr]!=s.n+1 {
    readAt[addr]=s.n+1
    at:=tv.GetCoords()
    fmt.Fprintf(tw,"%d\t%d\t%d\t%d\t%03x\t%02x\t%04x\n",s.n,at.Frame,at.Scanline,at.Clock,0x284,v.Mem.LastCPUData,addr)
   }
   if v.Mem.LastCPUWrite {
    target:=v.Mem.LastCPUAddressMapped
    if (target>=0x15 && target<=0x1a) || target==0x01 || (target>=0x294 && target<=0x297) {
      at:=tv.GetCoords()
      fmt.Fprintf(tw,"%d\t%d\t%d\t%d\t%02x\t%02x\t%04x\n",s.n,at.Frame,at.Scanline,at.Clock,target,v.Mem.LastCPUData,addr)
    }
   }
  if s.n>=len(tape){return govern.Ending,nil}
  if v.CPU.Jammed{return govern.Ending,fmt.Errorf("CPU jam at callback %d",s.n)}
  if s.n==lastFrame{return govern.Running,nil}
  // Force the already-cleared-stage flag only before the desired test
  // encounter. Nothing is written during the fight itself.
  a:=v.Mem.RAM.RAM[:]
  if s.n>=25 && startFight==0 && s.n%4==1 {
   if a[0x1f]&128!=0 {return govern.Ending,fmt.Errorf("title did not start")}
   if int(a[0x2a])==targetStage && a[0x35]==1 {
    startFight=s.n
   } else {a[0x3e]=0xc0}
  }
  new:=tape[s.n];lastFrame=s.n
  if startFight!=0 {new=steer(a); tape[s.n]=new}
  for _,on:=range []bool{false,true} {
   for _,x:=range []struct{mask byte;event ports.Event}{{1,ports.Fire},{16,ports.Up},{32,ports.Down},{64,ports.Left},{128,ports.Right}} {
    if (new&x.mask!=0)!=on||((last^new)&x.mask)==0 {continue}
    var d ports.EventData=on
    if x.event!=ports.Fire {d=ports.DataStickFalse;if on {d=ports.DataStickTrue}}
    if err:=send(plugging.PortLeft,x.event,d);err!=nil{return govern.Ending,err}
   }
   if new&2!=last&2 && (new&2!=0)==on {if err:=send(plugging.PortPanel,ports.PanelSetPlayer0Pro,on);err!=nil{return govern.Ending,err}}
  if new&4!=last&4 && (new&4!=0)==on {if err:=send(plugging.PortPanel,ports.PanelReset,on);err!=nil{return govern.Ending,err}}
  if new&8!=last&8 && (new&8!=0)==on {if err:=send(plugging.PortPanel,ports.PanelSelect,on);err!=nil{return govern.Ending,err}}
  }
  last=new
  return govern.Running,nil
 }))
 if startFight==0 {panic("fixture did not reach actual boss")}
 must(os.WriteFile(os.Args[3]+".input",tape,0644))
 must(json.NewEncoder(os.Stdout).Encode(map[string]any{"frames":s.n,"first_boss":startFight,"instructions":instructions,"minimum_SP":minSP,"maximum_stack_bytes":255-minSP,"bank_switches":switches,"gateways":addresses,"banks_at_instruction_boundary":visited}))
}
