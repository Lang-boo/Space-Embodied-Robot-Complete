using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using SolidWorks.Interop.sldworks;

public static class SerGeometryOnlyFinalizer
{
    public static string CloseAllDocuments()
    {
        ISldWorks sw = (ISldWorks)Activator.CreateInstance(
            Type.GetTypeFromProgID("SldWorks.Application"));
        int before = sw.GetDocumentCount();
        sw.CloseAllDocuments(true);
        int after = sw.GetDocumentCount();
        return "CLOSE_ALL_DOCUMENTS|" +
               before.ToString(CultureInfo.InvariantCulture) + "|" +
               after.ToString(CultureInfo.InvariantCulture);
    }

    public static string Run(string projectRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        ISldWorks sw = (ISldWorks)Activator.CreateInstance(
            Type.GetTypeFromProgID("SldWorks.Application"));
        sw.Visible = true;

        string cadRoot = Path.Combine(
            projectRoot,
            "20_engineering",
            "cad",
            "Space_Embodied_Robot_CAD_V0_1");
        var lines = new List<string>();
        FixAssembly(
            sw,
            Path.Combine(
                cadRoot,
                "03_B601_Interface",
                "B601_Reference_Assembly.SLDASM"),
            lines);
        FixAssembly(
            sw,
            Path.Combine(cadRoot, "Assembly", "12U_Master_Skeleton.SLDASM"),
            lines);
        string result = string.Join(System.Environment.NewLine, lines) +
                        System.Environment.NewLine;
        string evidenceDir = Path.Combine(cadRoot, "evidence");
        Directory.CreateDirectory(evidenceDir);
        File.WriteAllText(
            Path.Combine(evidenceDir, "finalizer.log"),
            result,
            new System.Text.UTF8Encoding(false));
        return result;
    }

    private static void FixAssembly(
        ISldWorks sw,
        string path,
        IList<string> lines)
    {
        int openErrors = 0;
        int openWarnings = 0;
        IModelDoc2 doc = sw.OpenDoc6(
            path, 2, 1, "", ref openErrors, ref openWarnings);
        if (doc == null || openErrors != 0)
        {
            throw new InvalidOperationException(
                "Cannot open assembly for finalization: " + path);
        }

        IAssemblyDoc assembly = (IAssemblyDoc)doc;
        int fixedCount = 0;
        object componentObject = assembly.GetComponents(true);
        if (componentObject is object[])
        {
            foreach (object item in (object[])componentObject)
            {
                IComponent2 component = (IComponent2)item;
                if (!component.IsFixed())
                {
                    component.Select4(false, null, false);
                    assembly.FixComponent();
                    component.DeSelect();
                }
                if (!component.IsFixed())
                {
                    throw new InvalidOperationException(
                        "Component could not be fixed: " + component.Name2);
                }
                fixedCount++;
            }
        }

        doc.EditRebuild3();
        int saveErrors = 0;
        int saveWarnings = 0;
        bool saved = doc.Extension.SaveAs(
            path, 0, 1, null, ref saveErrors, ref saveWarnings);
        if (!saved || saveErrors != 0)
        {
            throw new InvalidOperationException(
                "Cannot save finalized assembly: " + path);
        }
        lines.Add(
            "FIXED_ASSEMBLY|" + path + "|" +
            fixedCount.ToString(CultureInfo.InvariantCulture));
    }
}
