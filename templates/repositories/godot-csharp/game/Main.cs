using System.Globalization;
using Godot;
using Sample.Core;

namespace Sample;

public partial class Main : Control
{
    private Button _flash = null!;
    private Label _display = null!;
    private int _count = Counter.InitialCount;

    public override void _Ready()
    {
        _flash = GetNode<Button>("%Flash");
        _display = GetNode<Label>("%Count");
        _flash.Pressed += Advance;
        UpdateDisplay();

        var args = OS.GetCmdlineUserArgs();
        if (args.Length > 0 && args[0] == "--smoke")
        {
            _ = RunSmoke(args);
        }
    }

    private void Advance()
    {
        _count = Counter.Advance(_count);
        UpdateDisplay();
    }

    private void UpdateDisplay()
    {
        _display.Text = _count.ToString(CultureInfo.InvariantCulture);
    }

    private async Task RunSmoke(string[] args)
    {
        if (args is ["--smoke", "advance", var scene])
        {
            using var resource = ResourceLoader.Load<PackedScene>(scene);
            if (resource is null)
            {
                GD.PushError($"Cannot load scene resource: {scene}");
                GetTree().Quit(1);
                return;
            }
        }
        else if (args is not ["--smoke", "advance"])
        {
            GD.PushError("Usage: -- --smoke advance");
            GetTree().Quit(2);
            return;
        }

        try
        {
            var tree = GetTree();
            await ToSignal(tree, SceneTree.SignalName.ProcessFrame);
            await ToSignal(tree, SceneTree.SignalName.ProcessFrame);
            var before = _count;
            var initialDisplay = _display.Text;
            ClickFlash();

            var result = new Godot.Collections.Dictionary
            {
                ["before"] = before,
                ["initialDisplay"] = initialDisplay,
                ["after"] = _count,
                ["display"] = _display.Text
            };
            using var file = Godot.FileAccess.Open("user://smoke.json", Godot.FileAccess.ModeFlags.Write);
            if (file is null)
            {
                throw new IOException($"Cannot open user://smoke.json: {Godot.FileAccess.GetOpenError()}");
            }

            file.StoreString(Json.Stringify(result));
            tree.Quit();
        }
        catch (Exception error)
        {
            GD.PushError(error.ToString());
            GetTree().Quit(1);
        }
    }

    private void ClickFlash()
    {
        var center = _flash.GetGlobalRect().GetCenter();
        var viewport = GetViewport();
        using var motion = new InputEventMouseMotion { Position = center, GlobalPosition = center };
        using var click = new InputEventMouseButton
        {
            Position = center,
            GlobalPosition = center,
            ButtonIndex = MouseButton.Left
        };

        viewport.PushInput(motion, true);
        click.Pressed = true;
        click.ButtonMask = MouseButtonMask.Left;
        viewport.PushInput(click, true);
        click.Pressed = false;
        click.ButtonMask = 0;
        viewport.PushInput(click, true);
    }
}
