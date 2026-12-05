// @category GeometryDash
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.app.cmd.disassemble.DisassembleCommand;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import java.nio.file.*;
import java.util.*;

public class PhysicsTrace extends GhidraScript {
    @Override public void run() throws Exception {
        Path out=Path.of(getScriptArgs()[0]);
        Files.createDirectories(out);
        var decomp=new DecompInterface();
        int changed=0;
        for(var it=currentProgram.getFunctionManager().getFunctions(true);it.hasNext();){
            Function f=it.next();
            if(f.hasNoReturn() && !f.isExternal()) { f.setNoReturn(false); changed++; }
        }
        println("Cleared "+changed+" guessed no-return flags");
        long base=currentProgram.getImageBase().getOffset();
        long[][] ranges={
            {0x1974dc,0x1977a0}, {0x1b3348,0x1b3988}, {0x1b3b60,0x1b4278},
            {0x1b55c8,0x1b5a40}, {0x1b5e58,0x1b5ffc}, {0x1b5a60,0x1b5b14},
            {0x1b3a04,0x1b3b30}
        };
        String[] names={"PlayLayer_update","PlayerObject_update","PlayerObject_updateJump",
                       "PlayerObject_flipGravity","PlayerObject_hitGround","PlayerObject_playerIsFalling",
                       "PlayerObject_updateShipRotation"};
        boolean targeted=getScriptArgs().length>1 && getScriptArgs()[1].equals("targeted");
        if(targeted) for(int i=0;i<ranges.length;i++){
            Address entry=toAddr(base+ranges[i][0]), end=toAddr(base+ranges[i][1]-1);
            AddressSet bounds=new AddressSet(entry,end);
            new DisassembleCommand(entry,bounds,true).applyTo(currentProgram,monitor);
            Function f=getFunctionAt(entry);
            if(f==null) f=createFunction(entry,names[i]);
            if(f!=null) f.setBody(bounds);
        }
        decomp.openProgram(currentProgram);
        for(int i=0;i<ranges.length;i++){
            Address entry=toAddr(base+ranges[i][0]);
            Function f=getFunctionAt(entry);
            if(f==null){println("Missing "+names[i]+" at "+entry);continue;}
            var r=decomp.decompileFunction(f,60,monitor);
            String body=r.decompileCompleted()? r.getDecompiledFunction().getC():r.getErrorMessage();
            Files.writeString(out.resolve(names[i]+".txt"),"/* Analysis address: "+entry+" */\n"+body);
            println("Traced "+names[i]+" "+f.getBody().getNumAddresses()+" bytes.");
        }
        decomp.dispose();
    }
}
