using System;

var assembly = typeof(Demo.Api).Assembly;
if (assembly.GetName().Name != "Formulas" || assembly.ManifestModule.ScopeName != "Formulas.dll")
    throw new InvalidOperationException("Unexpected assembly or module name.");

int answer = Demo.Api.Answer();
Console.WriteLine($"Demo.Api.Answer() = {answer}");
return answer == 42 ? 0 : 1;
