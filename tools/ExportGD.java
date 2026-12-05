// Export Ghidra pseudocode for Geometry Dash game-side functions.
// @category GeometryDash
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.Pattern;

public class ExportGD extends GhidraScript {
    private static final Pattern SCOPES = Pattern.compile(
        "(?i)^(PlayLayer|PlayerObject|GameObject|GameManager|GameLevelManager|LevelTools|LevelEditorLayer|"
        +"GameSoundManager|GJ[A-Za-z0-9_]*|CCMenuItemSpriteExtra|MenuLayer|PauseLayer|LevelSelectLayer|"
        +"LevelInfoLayer|LevelSettingsLayer|EndLevelLayer|LoadingLayer|AppDelegate|EditorUI|"
        +"EffectGameObject|RingObject|StartPosObject|HardStreak|SimplePlayer|ObjectToolbox|"
        +"ChallengesPage|AchievementsLayer|OptionsLayer|GameToolbox|LocalLevelManager|"
        +"LevelSearchLayer|LevelBrowserLayer|EditorPauseLayer|ColorSelectPopup|CustomizeObjectLayer|"
        +"LevelSettingsObject|CustomSongWidget|UndoObject|UILayer|NumberInputLayer|"
        +"AnimatedSprite|CCSpritePlus|FMODAudioEngine|GameStatsManager)$");

    @Override public void run() throws Exception {
        var args = getScriptArgs();
        if (args.length < 1) throw new IllegalArgumentException("Output directory required");
        Path dir = Path.of(args[0]);
        Files.createDirectories(dir);
        boolean all = args.length > 1 && args[1].equals("all");
        var decomp = new DecompInterface();
        var opts = new DecompileOptions();
        opts.grabFromProgram(currentProgram);
        decomp.setOptions(opts);
        decomp.toggleCCode(true);
        decomp.toggleSyntaxTree(false);
        decomp.setSimplificationStyle("decompile");
        if (!decomp.openProgram(currentProgram)) throw new IOException("Cannot open program for decompilation");
        int ok=0, miss=0, part=-1;
        PrintWriter bodies = null;
        try (PrintWriter csv = new PrintWriter(Files.newBufferedWriter(dir.resolve("INDEX.tsv"), StandardCharsets.UTF_8))) {
            csv.println("address\tstatus\tfile\tfunction");
            FunctionIterator functions=currentProgram.getFunctionManager().getFunctions(true);
            while (functions.hasNext()&&!monitor.isCancelled()){
                Function f=functions.next();
                if(f.isExternal()||f.isThunk())continue;
                String name=f.getName(true), scope=f.getParentNamespace().getName();
                if(!all&&!SCOPES.matcher(scope).matches())continue;
                String addr=f.getEntryPoint().toString();
                var analysis=decomp.decompileFunction(f,3,monitor);
                if(!analysis.decompileCompleted()||analysis.getDecompiledFunction()==null){
                    csv.printf("%s\tfailed\t\t%s%n",addr,name);miss++;continue;
                }
                if(ok%100 == 0) {
                    if(bodies!=null) bodies.close();
                    part++;
                    bodies=new PrintWriter(Files.newBufferedWriter(dir.resolve(String.format("part-%03d.c.txt",part)), StandardCharsets.UTF_8));
                    bodies.println("/* Automated Ghidra pseudocode. Not buildable C/C++, not verified. */");
                }
                csv.printf("%s\tok\tpart-%03d.c.txt\t%s%n",addr,part,name);
                bodies.printf("%n/* %s %s */%n",addr,name);
                bodies.println(analysis.getDecompiledFunction().getC());
                ok++;
            }
            csv.flush();
            if(csv.checkError())throw new IOException("Could not write index");
        } finally {
            if(bodies!=null)bodies.close();
            decomp.dispose();
        }
        try(PrintWriter summary=new PrintWriter(Files.newBufferedWriter(dir.resolve("SUMMARY.txt")))){
            summary.printf("Game-side inferred scopes only: %s%nFunctions exported: %d%nFailed: %d%nCancelled: %s%n",!all,ok,miss,monitor.isCancelled());
        }
        println("Wrote "+ok+" functions; "+miss+" failed.");
    }
}
