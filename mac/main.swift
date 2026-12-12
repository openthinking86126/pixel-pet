import AppKit

func color(_ hex: Int) -> NSColor {
    NSColor(srgbRed: CGFloat(hex >> 16) / 255, green: CGFloat((hex >> 8) & 255) / 255,
            blue: CGFloat(hex & 255) / 255, alpha: 1)
}
let mint = color(0x79f3c9), muted = color(0xa4b6cc)
let testing = CommandLine.arguments.contains("--check")
final class PetView: NSView {
    var mood: Int32 = 0
    var sprites = ["idle","blink","flick"].map {
        NSImage(contentsOf: Bundle.main.url(forResource: $0, withExtension:"png")!)!
    }
    var start = Date()
    var bytes = [UInt8](repeating:0,count:240*240*4)
    override var isFlipped: Bool { true }
    override func draw(_ rect: NSRect) {
        let elapsed = Int(Date().timeIntervalSince(start)*1000)
        if mood == 0 {
            let idx = elapsed % 3700 < 135 ? 1 : (elapsed % 2800 < 310 ? 2 : 0)
            sprites[idx].draw(in:NSRect(x:4,y:2+4*sin(Double(elapsed)/370),width:247,height:247),
                              from:.zero,operation:.sourceOver,fraction:1,respectFlipped:true,hints:nil)
        } else {
            pp_preview(UInt32(truncatingIfNeeded:elapsed),mood,&bytes)
            let image = CGImage(width:240,height:240,bitsPerComponent:8,bitsPerPixel:32,bytesPerRow:960,
                space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGBitmapInfo(rawValue:CGImageAlphaInfo.noneSkipLast.rawValue),
                provider:CGDataProvider(data:Data(bytes) as CFData)!,decode:nil,shouldInterpolate:false,intent:.defaultIntent)!
            NSImage(cgImage:image,size:bounds.size).draw(in:bounds,from:.zero,operation:.sourceOver,fraction:1,respectFlipped:true,hints:nil)
        }
    }
}
final class Controller: NSObject, NSApplicationDelegate {
    let win = NSWindow(contentRect:NSRect(x:0,y:0,width:724,height:444),styleMask:[.titled,.closable,.miniaturizable,.fullSizeContentView],backing:.buffered,defer:false)
    let root = NSView()
    let port = NSPopUpButton()
    let pet = PetView(frame:NSRect(x:52,y:92,width:240,height:240))
    var away=NSTextField()
    var status = NSTextField(), headline = NSTextField(), caption = NSTextField()
    var controls:[NSButton] = []
    var timer:Timer?
    let queue=DispatchQueue(label:"pet.link")
    var fd:Int32 = -2
    var busy=false, online=true
    var sending: Date?
    var destination: Int32 = 0
    var last=Date()
    var sequence=0
    func label(_ text:String,_ x:Int,_ y:Int,_ w:Int,_ size:CGFloat,_ c:NSColor,mono:Bool=false) -> NSTextField {
        let v=NSTextField(labelWithString:text)
        v.font=mono ? .monospacedSystemFont(ofSize:size,weight:.medium) : .systemFont(ofSize:size,weight:size >= 22 ? .bold : .medium)
        v.textColor=c; v.frame=NSRect(x:x,y:y,width:w,height:Int(size*1.5)+2)
        root.addSubview(v); return v
    }
    func action(_ text:String,_ x:Int,_ y:Int,_ w:Int,_ n:Int) {
        let v=NSButton(title:text,target:self,action:#selector(click(_:)))
        v.tag=n;v.isBordered=false;v.wantsLayer=true
        v.frame=NSRect(x:x,y:y,width:w,height:n==0 ? 48 : 38)
        v.layer?.cornerRadius=12
        root.addSubview(v); controls.append(v)
    }
    func refresh() {
        let old=port.titleOfSelectedItem
        port.removeAllItems();port.addItem(withTitle:"Preview")
        let devs=(try? FileManager.default.contentsOfDirectory(atPath:"/dev")) ?? []
        for item in devs.sorted() where item.hasPrefix("cu.usbmodem") { port.addItem(withTitle:"/dev/"+item) }
        if let old=old,port.itemTitles.contains(old) { port.selectItem(withTitle:old) }
    }
    @objc func selectPort() {
        guard !busy else {return}
        let path=port.titleOfSelectedItem ?? "Preview"
        if fd>=0 { pp_close(fd) }
        fd=path=="Preview" ? -2 : pp_open(path)
        online=false
        call("STATUS")
    }
    @objc func refreshPorts(){ if !busy && sending==nil { refresh();selectPort() } }
    @objc func click(_ sender:NSButton) {
        guard !busy && sending==nil && online else{return}
        let cmd=[pet.mood==0 ? "DOCK":"HOME","PLAY",pet.mood==4 ? "WAKE":"NAP"][sender.tag]
        call(cmd)
    }
    func call(_ cmd:String) {
        guard !busy else {return}
        busy=true;port.isEnabled=false;let device=fd
        queue.async {
            let next=pp_call(device,cmd)
            DispatchQueue.main.async {
                self.busy=false;self.port.isEnabled=true;self.last=Date()
                if cmd=="DOCK" && next>0 { self.destination=next; self.sending=Date() }
                else if cmd != "STATUS" { self.sending=nil }
                self.online=next>=0
                if self.online {self.pet.mood=next}
                else if self.fd>=0 {pp_close(self.fd);self.fd = -1}
                self.updateUI()
                if testing {self.check(cmd,next)}
            }
        }
    }
    func updateUI(){
        let docked=pet.mood != 0
        let mood=["On your Mac","Landing…","On the display","Play time","Napping"][Int(pet.mood)]
        headline.stringValue=online ? mood : "No reply"
        status.stringValue=online ? (fd == -2 ? "●   PREVIEW   /   LOCAL" : "●   USB   /   ESP32-S3") : "○   OFFLINE   /   REFRESH"
        caption.stringValue=online ? (docked ? "DOT    /    LCD PREVIEW" : "DOT    /    DESKTOP") : "CHECK USB AND REFRESH"
        pet.isHidden = !online
        if fd>=0 && online && docked && sending==nil {
            pet.isHidden=true
            caption.stringValue="DOT    /    ON DEVICE"
        }
        away.isHidden = !(pet.isHidden && online)
        for (i,v) in controls.enumerated(){
            let enabled=online && sending==nil && (i==0 || docked)
            v.isEnabled=enabled
            v.layer?.backgroundColor=(i==0 && enabled ? mint : color(0x263447)).cgColor
            let text=[docked ? "Bring Dot back" : "Send to display  →","Play",pet.mood==4 ? "Wake":"Nap"][i]
            v.title=text
            v.attributedTitle=NSAttributedString(string:text,attributes:[.font:NSFont.systemFont(ofSize:15,weight:.semibold),
                 .foregroundColor:enabled ? (i==0 ? color(0x081d23):NSColor.white):color(0x8897a9)])
        }
    }
    func applicationDidFinishLaunching(_ notification:Notification) {
        win.title="Pixel Pet";win.contentView=root;win.titleVisibility = .hidden;win.titlebarAppearsTransparent=true
        win.appearance=NSAppearance(named:.darkAqua);win.isMovableByWindowBackground=true
        root.wantsLayer=true;root.layer?.backgroundColor=color(0x0d1623).cgColor
        let pane=NSView(frame:NSRect(x:24,y:28,width:296,height:349))
        pane.wantsLayer=true;pane.layer?.backgroundColor=color(0x091325).cgColor;pane.layer?.cornerRadius=24;root.addSubview(pane)
        away=label("Sent to Dot’s home  ✓",32,190,280,19,mint)
        away.alignment = .center
        root.addSubview(pet)
        _=label("Pixel Pet",102,397,184,17,.white)
        port.frame=NSRect(x:415,y:394,width:237,height:30)
        port.target=self;port.action=#selector(selectPort);root.addSubview(port);refresh()
        let reload=NSButton(title:"↻",target:self,action:#selector(refreshPorts))
        reload.frame=NSRect(x:652,y:393,width:50,height:32);root.addSubview(reload)
        _=label("01     /     PIXEL PET",365,328,325,13,mint,mono:true)
        headline=label("",363,249,350,35,.white)
        status=label("",365,219,320,13,muted,mono:true)
        caption=label("",40,55,264,13,muted,mono:true);caption.alignment = .center
        action("",365,135,314,0);action("",365,81,151,1);action("",528,81,151,2)
        _=label("Choose Preview or a USB board above.",365,37,342,13,muted)
        win.center();win.makeKeyAndOrderFront(nil);NSApp.activate(ignoringOtherApps:true)
        updateUI(); call("STATUS")
        timer=Timer.scheduledTimer(withTimeInterval:1.0/24,repeats:true){[weak self] _ in
            guard let self=self else{return}
            if let start=self.sending {
                let u=min(1,Date().timeIntervalSince(start)/0.68)
                self.pet.mood=0
                self.pet.frame.origin=NSPoint(x:52+730*u*u,y:92+abs(sin(3*Double.pi*u))*45)
                if u>=1 { self.sending=nil;self.pet.frame.origin=NSPoint(x:52,y:92);self.pet.mood=self.destination;self.updateUI() }
            }
            self.pet.needsDisplay=true;self.port.isEnabled = !self.busy && self.sending==nil
            if !testing && self.online && Date().timeIntervalSince(self.last)>1.1 {self.call("STATUS")}
        }
    }
    func check(_ cmd:String,_ value:Int32) {
        let expected:[Int32]=[0,1,3,4,2,0]
        precondition(value==expected[sequence])

        DispatchQueue.main.asyncAfter(deadline:.now()+(cmd=="DOCK" ? 0.85 : 0.28)) {
            precondition(self.pet.mood==value && self.controls[1].isEnabled == (value != 0))
            self.root.display()
            let bitmap=self.root.bitmapImageRepForCachingDisplay(in:self.root.bounds)!
            self.root.cacheDisplay(in:self.root.bounds,to:bitmap)
            let file="build/mac-\(cmd).png"
            try! bitmap.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:file))
            self.sequence+=1
            if self.sequence==expected.count { print("PASS preview handoff, play, nap, wake and return");exit(0) }
            self.controls[[0,1,2,2,0][self.sequence-1]].performClick(nil)
        }
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ sender:NSApplication)->Bool {true}
    func applicationWillTerminate(_ notification:Notification){timer?.invalidate()}
}
let app=NSApplication.shared
let controller=Controller()
app.delegate=controller
app.setActivationPolicy(.regular)
let menu=NSMenu(),item=NSMenuItem(),sub=NSMenu()
sub.addItem(withTitle:"Quit Pixel Pet",action:#selector(NSApplication.terminate(_:)),keyEquivalent:"q")
item.submenu=sub;menu.addItem(item);app.mainMenu=menu
app.run()
