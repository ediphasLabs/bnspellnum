using System;

namespace Ediphas.BnSpellNum
{
    /// <summary>Base class for every exception thrown by bnspellnum.</summary>
    public abstract class BnSpellNumException : ArgumentException
    {
        protected BnSpellNumException(string message) : base(message) { }

        /// <summary>The spec error code: <c>InvalidInput</c> or <c>OutOfRange</c>.</summary>
        public abstract string Code { get; }
    }

    /// <summary>The input is malformed (bad string, fraction where an integer is needed...).</summary>
    public sealed class InvalidInputException : BnSpellNumException
    {
        public InvalidInputException(string message) : base(message) { }

        public override string Code => "InvalidInput";
    }

    /// <summary>The input is well-formed but outside the allowed range.</summary>
    public sealed class OutOfRangeException : BnSpellNumException
    {
        public OutOfRangeException(string message) : base(message) { }

        public override string Code => "OutOfRange";
    }
}
