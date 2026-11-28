using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using Ediphas.BnSpellNum;
using Xunit;

namespace Ediphas.BnSpellNum.Tests
{
    /// <summary>Runs every shared conformance vector in spec/vectors.</summary>
    public class VectorsTests
    {
        private static string VectorDir()
        {
            var env = Environment.GetEnvironmentVariable("BNSPELLNUM_VECTORS");
            if (!string.IsNullOrEmpty(env)) return env!;
            for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir != null; dir = dir.Parent)
            {
                var candidate = Path.Combine(dir.FullName, "spec", "vectors");
                if (Directory.Exists(candidate)) return candidate;
            }
            throw new DirectoryNotFoundException("spec/vectors not found");
        }

        private static readonly Dictionary<string, JsonElement[]> Files =
            Directory.GetFiles(VectorDir(), "*.json").OrderBy(f => f, StringComparer.Ordinal)
                .ToDictionary(f => Path.GetFileName(f)!, f =>
                {
                    using var doc = JsonDocument.Parse(File.ReadAllText(f));
                    var root = doc.RootElement.Clone();
                    var fn = root.GetProperty("function").GetString()!;
                    return root.GetProperty("cases").EnumerateArray()
                        .Select(c => WithFunction(c, fn)).ToArray();
                });

        private static JsonElement WithFunction(JsonElement c, string fn)
        {
            if (c.TryGetProperty("function", out _)) return c.Clone();
            var dict = JsonSerializer.Deserialize<Dictionary<string, JsonElement>>(c.GetRawText())!;
            dict["function"] = JsonDocument.Parse(JsonSerializer.Serialize(fn)).RootElement.Clone();
            return JsonDocument.Parse(JsonSerializer.Serialize(dict)).RootElement.Clone();
        }

        public static IEnumerable<object[]> Cases()
            => Files.SelectMany(kv => Enumerable.Range(0, kv.Value.Length).Select(i => new object[] { kv.Key, i }));

        private static string Opt(JsonElement o, string k, string def)
            => o.TryGetProperty(k, out var v) ? v.GetString()! : def;

        private static bool OptBool(JsonElement o, string k)
            => o.TryGetProperty(k, out var v) && v.GetBoolean();

        // Options in the vectors are strings; unknown values must raise InvalidInput,
        // matching the dynamic ports (in C# they are enums, so the check lives here).
        private static Style StyleOf(string s) => s switch
        {
            "colloquial" => Style.Colloquial,
            "formal" => Style.Formal,
            _ => throw new InvalidInputException("unknown style " + s),
        };

        private static string Text(JsonElement v)
            => v.ValueKind == JsonValueKind.Number ? v.GetInt64().ToString() : v.GetString()!;

        private static string Call(string fn, JsonElement input, JsonElement o)
        {
            bool isNum = input.ValueKind == JsonValueKind.Number;
            switch (fn)
            {
                case "words":
                {
                    var st = StyleOf(Opt(o, "style", "colloquial"));
                    var ns = StyleOf(Opt(o, "negative_style", "formal"));
                    return isNum ? BnSpell.Words(input.GetInt64(), st, ns) : BnSpell.Words(input.GetString()!, st, ns);
                }
                case "ordinal":
                    return isNum ? BnSpell.Ordinal(input.GetInt64(), OptBool(o, "short"))
                                 : BnSpell.Ordinal(input.GetString()!, OptBool(o, "short"));
                case "year":
                {
                    var mode = Opt(o, "mode", "auto") switch
                    {
                        "auto" => YearMode.Auto,
                        "cardinal" => YearMode.Cardinal,
                        var m => throw new InvalidInputException("unknown mode " + m),
                    };
                    return isNum ? BnSpell.Year(input.GetInt64(), mode) : BnSpell.Year(input.GetString()!, mode);
                }
                case "date":
                {
                    var ds = Opt(o, "style", "spoken") switch
                    {
                        "spoken" => DateStyle.Spoken,
                        "short" => DateStyle.Short,
                        var s => throw new InvalidInputException("unknown date style " + s),
                    };
                    var a = input.EnumerateArray().ToArray();
                    if (a.All(x => x.ValueKind == JsonValueKind.Number))
                        return BnSpell.Date(a[0].GetInt32(), a[1].GetInt32(), a.Length > 2 ? a[2].GetInt32() : (int?)null, ds);
                    return BnSpell.Date(Text(a[0]), Text(a[1]), a.Length > 2 ? Text(a[2]) : null, ds);
                }
                case "currency":
                {
                    var st = StyleOf(Opt(o, "style", "colloquial"));
                    bool cheque = OptBool(o, "cheque");
                    return isNum ? BnSpell.Currency(input.GetInt64(), cheque, st) : BnSpell.Currency(input.GetString()!, cheque, st);
                }
                case "to_bn_digits":
                    return BnSpell.ToBnDigits(input.GetString()!);
                case "to_en_digits":
                    return BnSpell.ToEnDigits(input.GetString()!);
                default:
                    throw new InvalidOperationException("unknown function " + fn);
            }
        }

        [Theory]
        [MemberData(nameof(Cases))]
        public void Vector(string file, int index)
        {
            var c = Files[file][index];
            var fn = c.GetProperty("function").GetString()!;
            var input = c.GetProperty("input");
            var options = c.GetProperty("options");
            if (c.TryGetProperty("error", out var err))
            {
                var ex = Assert.ThrowsAny<BnSpellNumException>(() => Call(fn, input, options));
                Assert.Equal(err.GetString(), ex.Code);
            }
            else
            {
                Assert.Equal(c.GetProperty("expected").GetString(), Call(fn, input, options));
            }
        }

        [Fact]
        public void VectorsFound() => Assert.True(Cases().Count() > 500);
    }

    public class CSharpSpecificTests
    {
        [Fact]
        public void DecimalKeepsScale()
        {
            Assert.Equal("এক দশমিক পাঁচ শূন্য", BnSpell.Words(1.50m));
            Assert.Equal("এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা", BnSpell.Currency(1250.50m));
        }

        [Fact]
        public void BigIntegerWorks()
            => Assert.Equal("এক কোটি কোটি কোটি", BnSpell.Words(System.Numerics.BigInteger.Pow(10, 21)));

        [Fact]
        public void IntOverloadsResolve()
        {
            Assert.Equal(BnSpell.Words("5"), BnSpell.Words(5));
            Assert.Equal(BnSpell.Currency("1250"), BnSpell.Currency(1250));
            Assert.Equal("ষোলোই ডিসেম্বর উনিশশো একাত্তর", BnSpell.Date(16, 12, 1971));
        }

        [Fact]
        public void LongMinValue()
            => Assert.Equal(BnSpell.Words("-9223372036854775808"), BnSpell.Words(long.MinValue));

        [Fact]
        public void NullIsInvalidInput()
            => Assert.Throws<InvalidInputException>(() => BnSpell.Words((string)null!));

        [Fact]
        public void ExceptionsAreArgumentExceptions()
            => Assert.IsAssignableFrom<ArgumentException>(Assert.ThrowsAny<BnSpellNumException>(() => BnSpell.Ordinal(0)));
    }
}
