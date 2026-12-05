// @category GeometryDash
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Program;
import ghidra.framework.options.Options;
import java.util.Locale;
public class PhysicsPrep extends GhidraScript {
    @Override public void run() throws Exception {
        Options opts=currentProgram.getOptions(Program.ANALYSIS_PROPERTIES);
        for(String name:opts.getOptionNames()){
            String lower=name.toLowerCase(Locale.ROOT);
            if(lower.contains("non-return") && !name.contains(".")){
                opts.setBoolean(name,false);
                println("Disabled "+name);
            }
        }
    }
}
