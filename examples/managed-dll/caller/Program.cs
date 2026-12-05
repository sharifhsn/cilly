using System;

var assembly = typeof(Demo.Api).Assembly;
if (assembly.GetName().Name != "Formulas" || assembly.ManifestModule.ScopeName != "Formulas.dll")
    throw new InvalidOperationException("Unexpected assembly or module name.");

int answer = Demo.Api.Answer();
if (answer != 42 || Demo.Api.Identity(-7) != -7)
    throw new InvalidOperationException("Unexpected result from the emitted methods.");
var identity = typeof(Demo.Api).GetMethod(nameof(Demo.Api.Identity));
if (identity?.GetParameters()[0].Name != "value")
    throw new InvalidOperationException("Unexpected parameter name.");
Console.WriteLine($"Demo.Api.Answer() = {answer}");
