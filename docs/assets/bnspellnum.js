"use strict";
var bnspellnum = (() => {
  var __defProp = Object.defineProperty;
  var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
  var __getOwnPropNames = Object.getOwnPropertyNames;
  var __hasOwnProp = Object.prototype.hasOwnProperty;
  var __export = (target, all) => {
    for (var name in all)
      __defProp(target, name, { get: all[name], enumerable: true });
  };
  var __copyProps = (to, from, except, desc) => {
    if (from && typeof from === "object" || typeof from === "function") {
      for (let key of __getOwnPropNames(from))
        if (!__hasOwnProp.call(to, key) && key !== except)
          __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
    }
    return to;
  };
  var __toCommonJS = (mod) => __copyProps(__defProp({}, "__esModule", { value: true }), mod);

  // src/index.ts
  var index_exports = {};
  __export(index_exports, {
    BnSpellNumError: () => BnSpellNumError,
    InvalidInputError: () => InvalidInputError,
    OutOfRangeError: () => OutOfRangeError,
    SPEC_VERSION: () => SPEC_VERSION,
    VERSION: () => VERSION,
    currency: () => currency,
    date: () => date,
    default: () => index_default,
    ordinal: () => ordinal,
    toBnDigits: () => toBnDigits,
    toEnDigits: () => toEnDigits,
    words: () => words,
    year: () => year
  });

  // src/tables.ts
  var SPEC_VERSION = "1.0.0";
  var NUMBERS = ["\u09B6\u09C2\u09A8\u09CD\u09AF", "\u098F\u0995", "\u09A6\u09C1\u0987", "\u09A4\u09BF\u09A8", "\u099A\u09BE\u09B0", "\u09AA\u09BE\u0981\u099A", "\u099B\u09AF\u09BC", "\u09B8\u09BE\u09A4", "\u0986\u099F", "\u09A8\u09AF\u09BC", "\u09A6\u09B6", "\u098F\u0997\u09BE\u09B0\u09CB", "\u09AC\u09BE\u09B0\u09CB", "\u09A4\u09C7\u09B0\u09CB", "\u099A\u09CC\u09A6\u09CD\u09A6", "\u09AA\u09A8\u09C7\u09B0\u09CB", "\u09B7\u09CB\u09B2\u09CB", "\u09B8\u09A4\u09C7\u09B0\u09CB", "\u0986\u09A0\u09BE\u09B0\u09CB", "\u0989\u09A8\u09BF\u09B6", "\u09AC\u09BF\u09B6", "\u098F\u0995\u09C1\u09B6", "\u09AC\u09BE\u0987\u09B6", "\u09A4\u09C7\u0987\u09B6", "\u099A\u09AC\u09CD\u09AC\u09BF\u09B6", "\u09AA\u0981\u099A\u09BF\u09B6", "\u099B\u09BE\u09AC\u09CD\u09AC\u09BF\u09B6", "\u09B8\u09BE\u09A4\u09BE\u09B6", "\u0986\u09A0\u09BE\u09B6", "\u0989\u09A8\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09A4\u09CD\u09B0\u09BF\u09B6", "\u098F\u0995\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09AC\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09A4\u09C7\u09A4\u09CD\u09B0\u09BF\u09B6", "\u099A\u09CC\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09AA\u0981\u09AF\u09BC\u09A4\u09CD\u09B0\u09BF\u09B6", "\u099B\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09B8\u09BE\u0981\u0987\u09A4\u09CD\u09B0\u09BF\u09B6", "\u0986\u099F\u09A4\u09CD\u09B0\u09BF\u09B6", "\u0989\u09A8\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u098F\u0995\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u09AC\u09BF\u09AF\u09BC\u09BE\u09B2\u09CD\u09B2\u09BF\u09B6", "\u09A4\u09C7\u09A4\u09BE\u09B2\u09CD\u09B2\u09BF\u09B6", "\u099A\u09C1\u09AF\u09BC\u09BE\u09B2\u09CD\u09B2\u09BF\u09B6", "\u09AA\u0981\u09AF\u09BC\u09A4\u09BE\u09B2\u09CD\u09B2\u09BF\u09B6", "\u099B\u09C7\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u09B8\u09BE\u09A4\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u0986\u099F\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u0989\u09A8\u09AA\u099E\u09CD\u099A\u09BE\u09B6", "\u09AA\u099E\u09CD\u099A\u09BE\u09B6", "\u098F\u0995\u09BE\u09A8\u09CD\u09A8", "\u09AC\u09BE\u09B9\u09BE\u09A8\u09CD\u09A8", "\u09A4\u09BF\u09AA\u09CD\u09AA\u09BE\u09A8\u09CD\u09A8", "\u099A\u09C1\u09AF\u09BC\u09BE\u09A8\u09CD\u09A8", "\u09AA\u099E\u09CD\u099A\u09BE\u09A8\u09CD\u09A8", "\u099B\u09BE\u09AA\u09CD\u09AA\u09BE\u09A8\u09CD\u09A8", "\u09B8\u09BE\u09A4\u09BE\u09A8\u09CD\u09A8", "\u0986\u099F\u09BE\u09A8\u09CD\u09A8", "\u0989\u09A8\u09B7\u09BE\u099F", "\u09B7\u09BE\u099F", "\u098F\u0995\u09B7\u099F\u09CD\u099F\u09BF", "\u09AC\u09BE\u09B7\u099F\u09CD\u099F\u09BF", "\u09A4\u09C7\u09B7\u099F\u09CD\u099F\u09BF", "\u099A\u09CC\u09B7\u099F\u09CD\u099F\u09BF", "\u09AA\u0981\u09AF\u09BC\u09B7\u099F\u09CD\u099F\u09BF", "\u099B\u09C7\u09B7\u099F\u09CD\u099F\u09BF", "\u09B8\u09BE\u09A4\u09B7\u099F\u09CD\u099F\u09BF", "\u0986\u099F\u09B7\u099F\u09CD\u099F\u09BF", "\u0989\u09A8\u09B8\u09A4\u09CD\u09A4\u09B0", "\u09B8\u09A4\u09CD\u09A4\u09B0", "\u098F\u0995\u09BE\u09A4\u09CD\u09A4\u09B0", "\u09AC\u09BE\u09B9\u09BE\u09A4\u09CD\u09A4\u09B0", "\u09A4\u09BF\u09AF\u09BC\u09BE\u09A4\u09CD\u09A4\u09B0", "\u099A\u09C1\u09AF\u09BC\u09BE\u09A4\u09CD\u09A4\u09B0", "\u09AA\u0981\u099A\u09BE\u09A4\u09CD\u09A4\u09B0", "\u099B\u09BF\u09AF\u09BC\u09BE\u09A4\u09CD\u09A4\u09B0", "\u09B8\u09BE\u09A4\u09BE\u09A4\u09CD\u09A4\u09B0", "\u0986\u099F\u09BE\u09A4\u09CD\u09A4\u09B0", "\u0989\u09A8\u0986\u09B6\u09BF", "\u0986\u09B6\u09BF", "\u098F\u0995\u09BE\u09B6\u09BF", "\u09AC\u09BF\u09B0\u09BE\u09B6\u09BF", "\u09A4\u09BF\u09B0\u09BE\u09B6\u09BF", "\u099A\u09C1\u09B0\u09BE\u09B6\u09BF", "\u09AA\u0981\u099A\u09BE\u09B6\u09BF", "\u099B\u09BF\u09AF\u09BC\u09BE\u09B6\u09BF", "\u09B8\u09BE\u09A4\u09BE\u09B6\u09BF", "\u0985\u09B7\u09CD\u099F\u0986\u09B6\u09BF", "\u0989\u09A8\u09A8\u09AC\u09CD\u09AC\u0987", "\u09A8\u09AC\u09CD\u09AC\u0987", "\u098F\u0995\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09AC\u09BF\u09B0\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09A4\u09BF\u09B0\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u099A\u09C1\u09B0\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09AA\u0981\u099A\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u099B\u09BF\u09AF\u09BC\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09B8\u09BE\u09A4\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u0986\u099F\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09A8\u09BF\u09B0\u09BE\u09A8\u09AC\u09CD\u09AC\u0987"];
  var NUMBERS_FORMAL = ["\u09B6\u09C2\u09A8\u09CD\u09AF", "\u098F\u0995", "\u09A6\u09C1\u0987", "\u09A4\u09BF\u09A8", "\u099A\u09BE\u09B0", "\u09AA\u09BE\u0981\u099A", "\u099B\u09AF\u09BC", "\u09B8\u09BE\u09A4", "\u0986\u099F", "\u09A8\u09AF\u09BC", "\u09A6\u09B6", "\u098F\u0997\u09BE\u09B0\u09CB", "\u09AC\u09BE\u09B0\u09CB", "\u09A4\u09C7\u09B0\u09CB", "\u099A\u09CC\u09A6\u09CD\u09A6", "\u09AA\u09A8\u09C7\u09B0\u09CB", "\u09B7\u09CB\u09B2\u09CB", "\u09B8\u09A4\u09C7\u09B0\u09CB", "\u0986\u09A0\u09BE\u09B0\u09CB", "\u0989\u09A8\u09BF\u09B6", "\u09AC\u09BF\u09B6", "\u098F\u0995\u09C1\u09B6", "\u09AC\u09BE\u0987\u09B6", "\u09A4\u09C7\u0987\u09B6", "\u099A\u09AC\u09CD\u09AC\u09BF\u09B6", "\u09AA\u0981\u099A\u09BF\u09B6", "\u099B\u09BE\u09AC\u09CD\u09AC\u09BF\u09B6", "\u09B8\u09BE\u09A4\u09BE\u09B6", "\u0986\u09A0\u09BE\u09B6", "\u0989\u09A8\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09A4\u09CD\u09B0\u09BF\u09B6", "\u098F\u0995\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09AC\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09A4\u09C7\u09A4\u09CD\u09B0\u09BF\u09B6", "\u099A\u09CC\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09AA\u0981\u09AF\u09BC\u09A4\u09CD\u09B0\u09BF\u09B6", "\u099B\u09A4\u09CD\u09B0\u09BF\u09B6", "\u09B8\u09BE\u0981\u0987\u09A4\u09CD\u09B0\u09BF\u09B6", "\u0986\u099F\u09A4\u09CD\u09B0\u09BF\u09B6", "\u0989\u09A8\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u098F\u0995\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u09AC\u09BF\u09AF\u09BC\u09BE\u09B2\u09CD\u09B2\u09BF\u09B6", "\u09A4\u09C7\u09A4\u09BE\u09B2\u09CD\u09B2\u09BF\u09B6", "\u099A\u09C1\u09AF\u09BC\u09BE\u09B2\u09CD\u09B2\u09BF\u09B6", "\u09AA\u0981\u09AF\u09BC\u09A4\u09BE\u09B2\u09CD\u09B2\u09BF\u09B6", "\u099B\u09C7\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u09B8\u09BE\u09A4\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u0986\u099F\u099A\u09B2\u09CD\u09B2\u09BF\u09B6", "\u0989\u09A8\u09AA\u099E\u09CD\u099A\u09BE\u09B6", "\u09AA\u099E\u09CD\u099A\u09BE\u09B6", "\u098F\u0995\u09BE\u09A8\u09CD\u09A8", "\u09AC\u09BE\u09B9\u09BE\u09A8\u09CD\u09A8", "\u09A4\u09BF\u09AA\u09CD\u09AA\u09BE\u09A8\u09CD\u09A8", "\u099A\u09C1\u09AF\u09BC\u09BE\u09A8\u09CD\u09A8", "\u09AA\u099E\u09CD\u099A\u09BE\u09A8\u09CD\u09A8", "\u099B\u09BE\u09AA\u09CD\u09AA\u09BE\u09A8\u09CD\u09A8", "\u09B8\u09BE\u09A4\u09BE\u09A8\u09CD\u09A8", "\u0986\u099F\u09BE\u09A8\u09CD\u09A8", "\u0989\u09A8\u09B7\u09BE\u099F", "\u09B7\u09BE\u099F", "\u098F\u0995\u09B7\u099F\u09CD\u099F\u09BF", "\u09AC\u09BE\u09B7\u099F\u09CD\u099F\u09BF", "\u09A4\u09C7\u09B7\u099F\u09CD\u099F\u09BF", "\u099A\u09CC\u09B7\u099F\u09CD\u099F\u09BF", "\u09AA\u0981\u09AF\u09BC\u09B7\u099F\u09CD\u099F\u09BF", "\u099B\u09C7\u09B7\u099F\u09CD\u099F\u09BF", "\u09B8\u09BE\u09A4\u09B7\u099F\u09CD\u099F\u09BF", "\u0986\u099F\u09B7\u099F\u09CD\u099F\u09BF", "\u0989\u09A8\u09B8\u09A4\u09CD\u09A4\u09B0", "\u09B8\u09A4\u09CD\u09A4\u09B0", "\u098F\u0995\u09BE\u09A4\u09CD\u09A4\u09B0", "\u09AC\u09BE\u09B9\u09BE\u09A4\u09CD\u09A4\u09B0", "\u09A4\u09BF\u09AF\u09BC\u09BE\u09A4\u09CD\u09A4\u09B0", "\u099A\u09C1\u09AF\u09BC\u09BE\u09A4\u09CD\u09A4\u09B0", "\u09AA\u0981\u099A\u09BE\u09A4\u09CD\u09A4\u09B0", "\u099B\u09BF\u09AF\u09BC\u09BE\u09A4\u09CD\u09A4\u09B0", "\u09B8\u09BE\u09A4\u09BE\u09A4\u09CD\u09A4\u09B0", "\u0986\u099F\u09BE\u09A4\u09CD\u09A4\u09B0", "\u0989\u09A8\u0986\u09B6\u09BF", "\u0986\u09B6\u09BF", "\u098F\u0995\u09BE\u09B6\u09BF", "\u09AC\u09BF\u09B0\u09BE\u09B6\u09BF", "\u09A4\u09BF\u09B0\u09BE\u09B6\u09BF", "\u099A\u09C1\u09B0\u09BE\u09B6\u09BF", "\u09AA\u0981\u099A\u09BE\u09B6\u09BF", "\u099B\u09BF\u09AF\u09BC\u09BE\u09B6\u09BF", "\u09B8\u09BE\u09A4\u09BE\u09B6\u09BF", "\u0985\u09B7\u09CD\u099F\u0986\u09B6\u09BF", "\u0989\u09A8\u09A8\u09AC\u09CD\u09AC\u0987", "\u09A8\u09AC\u09CD\u09AC\u0987", "\u098F\u0995\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09AC\u09BF\u09B0\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09A4\u09BF\u09B0\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u099A\u09C1\u09B0\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09AA\u0981\u099A\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u099B\u09BF\u09AF\u09BC\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09B8\u09BE\u09A4\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u0986\u099F\u09BE\u09A8\u09AC\u09CD\u09AC\u0987", "\u09A8\u09BF\u09B0\u09BE\u09A8\u09AC\u09CD\u09AC\u0987"];
  var HUNDRED_COLLOQUIAL = "\u09B6\u09CB";
  var HUNDRED_FORMAL = "\u09B6\u09A4";
  var THOUSAND = "\u09B9\u09BE\u099C\u09BE\u09B0";
  var LAKH = "\u09B2\u09BE\u0996";
  var CRORE = "\u0995\u09CB\u099F\u09BF";
  var POINT = "\u09A6\u09B6\u09AE\u09BF\u0995";
  var NEGATIVE_FORMAL = "\u098B\u09A3\u09BE\u09A4\u09CD\u09AE\u0995";
  var NEGATIVE_COLLOQUIAL = "\u09AE\u09BE\u0987\u09A8\u09BE\u09B8";
  var BN_DIGITS = ["\u09E6", "\u09E7", "\u09E8", "\u09E9", "\u09EA", "\u09EB", "\u09EC", "\u09ED", "\u09EE", "\u09EF"];
  var ORDINALS = ["\u09AA\u09CD\u09B0\u09A5\u09AE", "\u09A6\u09CD\u09AC\u09BF\u09A4\u09C0\u09AF\u09BC", "\u09A4\u09C3\u09A4\u09C0\u09AF\u09BC", "\u099A\u09A4\u09C1\u09B0\u09CD\u09A5", "\u09AA\u099E\u09CD\u099A\u09AE", "\u09B7\u09B7\u09CD\u09A0", "\u09B8\u09AA\u09CD\u09A4\u09AE", "\u0985\u09B7\u09CD\u099F\u09AE", "\u09A8\u09AC\u09AE", "\u09A6\u09B6\u09AE"];
  var ORDINALS_SHORT = ["\u09E7\u09AE", "\u09E8\u09AF\u09BC", "\u09E9\u09AF\u09BC", "\u09EA\u09B0\u09CD\u09A5", "\u09EB\u09AE", "\u09EC\u09B7\u09CD\u09A0", "\u09ED\u09AE", "\u09EE\u09AE", "\u09EF\u09AE", "\u09E7\u09E6\u09AE"];
  var ORDINAL_SUFFIX = "\u09A4\u09AE";
  var MONTHS = ["\u099C\u09BE\u09A8\u09C1\u09AF\u09BC\u09BE\u09B0\u09BF", "\u09AB\u09C7\u09AC\u09CD\u09B0\u09C1\u09AF\u09BC\u09BE\u09B0\u09BF", "\u09AE\u09BE\u09B0\u09CD\u099A", "\u098F\u09AA\u09CD\u09B0\u09BF\u09B2", "\u09AE\u09C7", "\u099C\u09C1\u09A8", "\u099C\u09C1\u09B2\u09BE\u0987", "\u0986\u0997\u09B8\u09CD\u099F", "\u09B8\u09C7\u09AA\u09CD\u099F\u09C7\u09AE\u09CD\u09AC\u09B0", "\u0985\u0995\u09CD\u099F\u09CB\u09AC\u09B0", "\u09A8\u09AD\u09C7\u09AE\u09CD\u09AC\u09B0", "\u09A1\u09BF\u09B8\u09C7\u09AE\u09CD\u09AC\u09B0"];
  var MONTH_DAYS = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  var SPOKEN_DAYS = ["", "\u09AA\u09B9\u09C7\u09B2\u09BE", "\u09A6\u09CB\u09B8\u09B0\u09BE", "\u09A4\u09C7\u09B8\u09B0\u09BE", "\u099A\u09CC\u09A0\u09BE"];
  var DAY_SUFFIX_SHORT = ["", "\u09B2\u09BE", "\u09B0\u09BE", "\u09B0\u09BE", "\u09A0\u09BE", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7", "\u09B6\u09C7"];
  var DAY_SUFFIX_SPOKEN = ["", "", "", "", "", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u0987", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7", "\u09C7"];
  var TAKA = "\u099F\u09BE\u0995\u09BE";
  var PAISA = "\u09AA\u09AF\u09BC\u09B8\u09BE";
  var CHEQUE_SUFFIX = "\u09AE\u09BE\u09A4\u09CD\u09B0";

  // src/index.ts
  var VERSION = "0.1.1";
  var BnSpellNumError = class extends Error {
    constructor(code, message) {
      super(message);
      this.code = code;
      this.name = new.target.name;
      Object.setPrototypeOf(this, new.target.prototype);
    }
  };
  var InvalidInputError = class extends BnSpellNumError {
    constructor(message) {
      super("InvalidInput", message);
    }
  };
  var OutOfRangeError = class extends BnSpellNumError {
    constructor(message) {
      super("OutOfRange", message);
    }
  };
  var NUMBER_RE = /^-?[0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?$/;
  var WS_RE = /^[ \t\n\r\f\v]+|[ \t\n\r\f\v]+$/g;
  var BN_DIGIT_RE = /[০-৯]/g;
  var EN_DIGIT_RE = /[0-9]/g;
  function show(v) {
    return typeof v === "string" ? JSON.stringify(v) : String(v);
  }
  function parseNumber(value) {
    let s;
    if (typeof value === "bigint") {
      s = value.toString();
    } else if (typeof value === "number") {
      if (!Number.isSafeInteger(value)) {
        throw new InvalidInputError(
          `${value} is not a safe integer; pass a string or bigint for decimals and large values`
        );
      }
      s = value.toString();
    } else if (typeof value === "string") {
      s = toEnDigits(value.replace(WS_RE, ""));
    } else {
      throw new InvalidInputError(`unsupported input type: ${typeof value}`);
    }
    if (!NUMBER_RE.test(s)) throw new InvalidInputError(`not a valid number: ${show(value)}`);
    let negative = s.startsWith("-");
    if (negative) s = s.slice(1);
    s = s.replace(/,/g, "");
    const dot = s.indexOf(".");
    const intPart = dot < 0 ? s : s.slice(0, dot);
    const frac = dot < 0 ? null : s.slice(dot + 1);
    const digits = intPart.replace(/^0+/, "") || "0";
    if (digits === "0" && (frac === null || /^0*$/.test(frac))) negative = false;
    return { negative, digits, frac };
  }
  function parseInteger(value) {
    const p = parseNumber(value);
    if (p.frac !== null) throw new InvalidInputError(`expected an integer: ${show(value)}`);
    return { negative: p.negative, digits: p.digits };
  }
  function smallInt(digits) {
    return digits.length <= 9 ? Number(digits) : 1e9;
  }
  function option(name, value, allowed) {
    if (!allowed.includes(value)) {
      throw new InvalidInputError(`${name} must be one of ${allowed.join(", ")}, got ${show(value)}`);
    }
    return value;
  }
  function cardinal(d, table, hundred) {
    if (d.length <= 2) return table[Number(d)];
    const parts = [];
    if (d.length > 7) {
      parts.push(cardinal(d.slice(0, -7), table, hundred), CRORE);
      d = d.slice(-7);
    }
    let r = Number(d);
    if (r >= 1e5) {
      parts.push(table[Math.floor(r / 1e5)], LAKH);
      r %= 1e5;
    }
    if (r >= 1e3) {
      parts.push(table[Math.floor(r / 1e3)], THOUSAND);
      r %= 1e3;
    }
    if (r >= 100) {
      parts.push(table[Math.floor(r / 100)] + hundred);
      r %= 100;
    }
    if (r > 0) parts.push(table[r]);
    return parts.join(" ");
  }
  function styleTables(style) {
    return option("style", style, ["colloquial", "formal"]) === "formal" ? [NUMBERS_FORMAL, HUNDRED_FORMAL] : [NUMBERS, HUNDRED_COLLOQUIAL];
  }
  function increment(d) {
    const digits = d.split("");
    for (let i = digits.length - 1; i >= 0; i--) {
      if (digits[i] === "9") {
        digits[i] = "0";
      } else {
        digits[i] = String.fromCharCode(digits[i].charCodeAt(0) + 1);
        return digits.join("");
      }
    }
    return "1" + digits.join("");
  }
  function yearWords(digits, mode) {
    if (mode === "auto" && digits.length === 4 && digits[0] === "1" && digits[1] !== "0") {
      const hi = Number(digits.slice(0, 2));
      const lo = Number(digits.slice(2));
      const out = NUMBERS[hi] + HUNDRED_COLLOQUIAL;
      return lo > 0 ? out + " " + NUMBERS[lo] : out;
    }
    return cardinal(digits, NUMBERS, HUNDRED_COLLOQUIAL);
  }
  function asText(s) {
    if (typeof s === "string") return s;
    if (typeof s === "bigint" || typeof s === "number" && Number.isSafeInteger(s)) return s.toString();
    throw new InvalidInputError(`expected a string or integer, got ${typeof s}`);
  }
  function words(n, options = {}) {
    const [table, hundred] = styleTables(options.style ?? "colloquial");
    const negStyle = option("negativeStyle", options.negativeStyle ?? "formal", ["formal", "colloquial"]);
    const { negative, digits, frac } = parseNumber(n);
    let out = cardinal(digits, table, hundred);
    if (frac !== null) {
      out += " " + POINT + " " + frac.split("").map((c) => table[Number(c)]).join(" ");
    }
    if (negative) {
      out = (negStyle === "formal" ? NEGATIVE_FORMAL : NEGATIVE_COLLOQUIAL) + " " + out;
    }
    return out;
  }
  function ordinal(n, options = {}) {
    const { negative, digits } = parseInteger(n);
    if (negative || digits === "0") throw new OutOfRangeError(`ordinal needs n >= 1, got ${show(n)}`);
    const k = smallInt(digits);
    if (k <= 10) return (options.short ? ORDINALS_SHORT : ORDINALS)[k - 1];
    if (options.short) return toBnDigits(digits) + ORDINAL_SUFFIX;
    return cardinal(digits, NUMBERS, HUNDRED_COLLOQUIAL) + ORDINAL_SUFFIX;
  }
  function year(n, options = {}) {
    const mode = option("mode", options.mode ?? "auto", ["auto", "cardinal"]);
    const { negative, digits } = parseInteger(n);
    if (negative) throw new OutOfRangeError(`year must not be negative, got ${show(n)}`);
    return yearWords(digits, mode);
  }
  function date(day, month, options = {}) {
    const style = option("style", options.style ?? "spoken", ["spoken", "short"]);
    const dp = parseInteger(day);
    const mp = parseInteger(month);
    const m = mp.negative ? -1 : smallInt(mp.digits);
    if (m < 1 || m > 12) throw new OutOfRangeError(`month must be 1-12, got ${show(month)}`);
    let yDigits = null;
    if (options.year !== void 0 && options.year !== null) {
      const yp = parseInteger(options.year);
      if (yp.negative || yp.digits === "0") throw new OutOfRangeError(`year must be >= 1, got ${show(options.year)}`);
      yDigits = yp.digits;
    }
    const d = dp.negative ? -1 : smallInt(dp.digits);
    let maxDay = MONTH_DAYS[m - 1];
    if (m === 2 && yDigits !== null) {
      const y = Number(yDigits.slice(-4));
      if (!(y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0))) maxDay = 28;
    }
    if (d < 1 || d > maxDay) throw new OutOfRangeError(`day ${show(day)} is not valid for month ${m}`);
    let out;
    if (style === "short") out = toBnDigits(String(d)) + DAY_SUFFIX_SHORT[d];
    else if (d <= 4) out = SPOKEN_DAYS[d];
    else out = NUMBERS[d] + DAY_SUFFIX_SPOKEN[d];
    out += " " + MONTHS[m - 1];
    if (yDigits !== null) out += " " + (style === "short" ? toBnDigits(yDigits) : yearWords(yDigits, "auto"));
    return out;
  }
  function currency(amount, options = {}) {
    const [table, hundred] = styleTables(options.style ?? "colloquial");
    const p = parseNumber(amount);
    if (p.negative) throw new OutOfRangeError(`currency amount must not be negative, got ${show(amount)}`);
    let taka = p.digits;
    const f = (p.frac ?? "").padEnd(2, "0");
    let paisa = Number(f.slice(0, 2));
    if (f.length > 2 && f[2] >= "5") paisa += 1;
    if (paisa === 100) {
      paisa = 0;
      taka = increment(taka);
    }
    let out;
    if (taka !== "0" || paisa === 0) {
      out = cardinal(taka, table, hundred) + " " + TAKA;
      if (paisa > 0) out += " " + table[paisa] + " " + PAISA;
    } else {
      out = table[paisa] + " " + PAISA;
    }
    if (options.cheque) out += " " + CHEQUE_SUFFIX;
    return out;
  }
  function toBnDigits(s) {
    return asText(s).replace(EN_DIGIT_RE, (c) => BN_DIGITS[c.charCodeAt(0) - 48]);
  }
  function toEnDigits(s) {
    return asText(s).replace(BN_DIGIT_RE, (c) => String(c.charCodeAt(0) - 2534));
  }
  var bnspellnum = { words, ordinal, year, date, currency, toBnDigits, toEnDigits };
  var index_default = bnspellnum;
  return __toCommonJS(index_exports);
})();
