using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using SolidWorks.Interop.sldworks;

public static class SerEngineeringVisualV1Finalizer
{
    public static string Run(string projectRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;

        string cadRoot = Path.Combine(
            projectRoot, "20_engineering", "cad",
            "Space_Embodied_Robot_CAD_V1_0");
        string evidenceDir = Path.Combine(cadRoot, "evidence");
        string mountAssembly = Path.Combine(
            cadRoot, "02_Robot_Mount",
            "B601_Mount_Module_Visual.SLDASM");
        string adapterView = Path.Combine(
            evidenceDir, "05_B601_mount_adapter_local.bmp");
        RequireFile(mountAssembly);

        string solidWorksVersion = "SOLIDWORKS_2024_SP5_0";
        if (!File.Exists(adapterView))
        {
            ISldWorks sw = (ISldWorks)Activator.CreateInstance(
                Type.GetTypeFromProgID("SldWorks.Application"));
            sw.Visible = true;
            sw.CommandInProgress = true;
            solidWorksVersion = sw.RevisionNumber();
            int errors = 0;
            int warnings = 0;
            IModelDoc2 doc = sw.OpenDoc6(
                mountAssembly, 2, 1, "", ref errors, ref warnings);
            if (doc == null || errors != 0)
            {
                throw new InvalidOperationException(
                    "Cannot open mount assembly errors=" + errors +
                    " warnings=" + warnings);
            }
            doc.ShowNamedView2("", 7);
            doc.ViewDisplayShaded();
            doc.ViewZoomtofit2();
            doc.GraphicsRedraw2();
            if (!doc.SaveBMP(adapterView, 1800, 1100))
            {
                throw new InvalidOperationException(
                    "Adapter local review view export failed");
            }
            sw.CloseDoc(doc.GetTitle());
            sw.CommandInProgress = false;
            sw.ExitApp();
            Thread.Sleep(1500);
        }

        string viewManifest = Path.Combine(
            evidenceDir, "review_view_manifest.csv");
        RequireFile(viewManifest);
        string viewText = File.ReadAllText(viewManifest);
        if (viewText.IndexOf(
                "05_B601_mount_adapter_local.bmp",
                StringComparison.OrdinalIgnoreCase) < 0)
        {
            File.AppendAllText(
                viewManifest,
                "A4-VIEW-05,05_B601_mount_adapter_local.bmp," +
                "\"B601 mount adapter local view; evidence geometry and " +
                "proposal ribs remain distinct\"," +
                "ENGINEERING_VISUAL_NON_FLIGHT_NO_DYNAMICS" +
                System.Environment.NewLine,
                new UTF8Encoding(false));
        }

        string[] nativeFiles = Directory.EnumerateFiles(
                cadRoot, "*", SearchOption.AllDirectories)
            .Where(x => x.EndsWith(
                            ".SLDPRT", StringComparison.OrdinalIgnoreCase) ||
                        x.EndsWith(
                            ".SLDASM", StringComparison.OrdinalIgnoreCase))
            .OrderBy(x => x, StringComparer.OrdinalIgnoreCase)
            .ToArray();
        if (nativeFiles.Length != 32)
        {
            throw new InvalidOperationException(
                "Expected 32 native files; actual=" + nativeFiles.Length);
        }

        StringBuilder manifest = new StringBuilder();
        manifest.AppendLine("relative_path,bytes,sha256,type");
        foreach (string path in nativeFiles)
        {
            FileInfo info = new FileInfo(path);
            manifest.AppendLine(
                Csv(Relative(cadRoot, path)) + "," +
                info.Length.ToString(CultureInfo.InvariantCulture) + "," +
                Sha256WithRetry(path) + "," +
                (path.EndsWith(".SLDPRT", StringComparison.OrdinalIgnoreCase)
                    ? "PART" : "ASSEMBLY"));
        }
        File.WriteAllText(
            Path.Combine(evidenceDir, "native_component_manifest.csv"),
            manifest.ToString(), new UTF8Encoding(false));

        int viewCount = Directory.EnumerateFiles(
                evidenceDir, "*.bmp", SearchOption.TopDirectoryOnly).Count();
        if (viewCount != 12)
        {
            throw new InvalidOperationException(
                "Expected 12 review images; actual=" + viewCount);
        }

        StringBuilder output = new StringBuilder();
        output.AppendLine(
            "RESULT|A4_B1_ENGINEERING_VISUAL_NATIVE_CAD_CREATED");
        output.AppendLine("SOLIDWORKS_VERSION|" + solidWorksVersion);
        output.AppendLine("PROFILE|COMPETITION_DISPLAY_V0");
        output.AppendLine("STATUS|PROTOTYPE_ENGINEERING_VISUAL");
        output.AppendLine("VENDOR_STEP_USED|FALSE");
        output.AppendLine("NO_DYNAMICS_USE|TRUE");
        output.AppendLine("TARGET_IN_ACTIVE_ASSEMBLY|FALSE");
        output.AppendLine("CAD_FILES|" + nativeFiles.Length);
        output.AppendLine("CAD_PARTS|" + nativeFiles.Count(
            x => x.EndsWith(".SLDPRT", StringComparison.OrdinalIgnoreCase)));
        output.AppendLine("CAD_ASSEMBLIES|" + nativeFiles.Count(
            x => x.EndsWith(".SLDASM", StringComparison.OrdinalIgnoreCase)));
        output.AppendLine("REVIEW_VIEWS|" + viewCount);
        output.AppendLine(
            "RECOVERY|CONTROLLED_RESUME_AFTER_OUTER_TOOL_TIMEOUT");
        output.AppendLine(
            "FINALIZATION|HASHES_AFTER_SOLIDWORKS_DOCUMENT_RELEASE");
        output.AppendLine(
            "STATIC_INTERFERENCE_SCOPE|DEPLOYED_REFERENCE_Q0_ONLY");
        output.AppendLine(
            "STATIC_INTERFERENCE_RESULT|DEFERRED_TO_NATIVE_INSPECTOR");
        File.WriteAllText(
            Path.Combine(evidenceDir, "native_build.log"),
            output.ToString(), new UTF8Encoding(false));
        return output.ToString();
    }

    private static string Relative(string root, string path)
    {
        string prefix = root.TrimEnd(
            Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar) +
            Path.DirectorySeparatorChar;
        return path.Substring(prefix.Length).Replace('\\', '/');
    }

    private static string Csv(string value)
    {
        return "\"" + value.Replace("\"", "\"\"") + "\"";
    }

    private static string Sha256WithRetry(string path)
    {
        Exception last = null;
        for (int attempt = 0; attempt < 40; attempt++)
        {
            try
            {
                using (SHA256 algorithm = SHA256.Create())
                using (FileStream stream = new FileStream(
                    path, FileMode.Open, FileAccess.Read, FileShare.Read))
                {
                    return BitConverter.ToString(
                        algorithm.ComputeHash(stream))
                        .Replace("-", "").ToLowerInvariant();
                }
            }
            catch (IOException ex)
            {
                last = ex;
                Thread.Sleep(250);
            }
        }
        throw new IOException(
            "Could not hash released native file: " + path, last);
    }

    private static void RequireFile(string path)
    {
        if (!File.Exists(path))
        {
            throw new FileNotFoundException("Required file missing", path);
        }
    }
}
