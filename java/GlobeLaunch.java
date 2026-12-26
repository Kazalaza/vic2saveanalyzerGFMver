import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;

import org.victoria2.tools.vic2sgea.globe.GlobeServer;
import org.victoria2.tools.vic2sgea.gui.AppState;
import org.victoria2.tools.vic2sgea.main.Report;

/**
 * Opens The Great Analyzer's globe on one save, without the rest of its windows.
 *
 * Reads three lines from standard input, in UTF-8: the save, the game folder and
 * the mod folder (empty for none). Prints "GLOBE <address>" once the page is
 * being served, and runs until standard input closes, so it never outlives the
 * program that started it.
 *
 * Build: javac --release 17 -cp "globe3d/lib/*" -d java java/GlobeLaunch.java
 */
public final class GlobeLaunch {
    public static void main(String[] args) throws Exception {
        BufferedReader in = new BufferedReader(
                new InputStreamReader(System.in, StandardCharsets.UTF_8));
        String save = in.readLine();
        String game = in.readLine();
        String mod = in.readLine();
        if (save == null || game == null) {
            System.exit(2);
        }
        // AppState.setReport would start their desktop toolkit; the globe only
        // reads the field.
        Field field = AppState.class.getDeclaredField("report");
        field.setAccessible(true);
        field.set(null, new Report(save, game, mod == null || mod.isEmpty() ? null : mod));
        // Not through GlobeMain: that is a desktop application and wants a toolkit.
        GlobeServer server = new GlobeServer();
        server.start(Integer.getInteger("globe.port", 18736));
        System.out.println("GLOBE " + server.url());
        System.out.flush();
        while (in.readLine() != null) {
            // nothing more is sent; waiting for the other end to close
        }
        System.exit(0);
    }
}
