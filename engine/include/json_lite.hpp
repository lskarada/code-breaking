#pragma once

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iomanip>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <variant>
#include <vector>

namespace cf::json {

struct Value;
using Array = std::vector<Value>;
using Object = std::map<std::string, Value>;

struct Value {
    enum class Type { Null, Bool, Number, String, Array, Object };
    Type type = Type::Null;
    bool bval = false;
    double nval = 0.0;
    std::string sval;
    Array aval;
    Object oval;

    Value() = default;
    static Value make_null() { return Value(); }
    static Value make_bool(bool b) { Value v; v.type = Type::Bool; v.bval = b; return v; }
    static Value make_num(double n) { Value v; v.type = Type::Number; v.nval = n; return v; }
    static Value make_int(int64_t n) { Value v; v.type = Type::Number; v.nval = static_cast<double>(n); return v; }
    static Value make_str(std::string s) { Value v; v.type = Type::String; v.sval = std::move(s); return v; }
    static Value make_array(Array a = {}) { Value v; v.type = Type::Array; v.aval = std::move(a); return v; }
    static Value make_object(Object o = {}) { Value v; v.type = Type::Object; v.oval = std::move(o); return v; }

    bool is_null() const { return type == Type::Null; }
    bool is_bool() const { return type == Type::Bool; }
    bool is_number() const { return type == Type::Number; }
    bool is_string() const { return type == Type::String; }
    bool is_array() const { return type == Type::Array; }
    bool is_object() const { return type == Type::Object; }

    bool has(const std::string& k) const {
        return type == Type::Object && oval.find(k) != oval.end();
    }

    const Value& at(const std::string& k) const {
        auto it = oval.find(k);
        if (it == oval.end()) throw std::runtime_error("Missing JSON key: " + k);
        return it->second;
    }

    std::string get_str(const std::string& k, const std::string& def = "") const {
        if (!has(k)) return def;
        const auto& v = oval.at(k);
        return v.is_string() ? v.sval : def;
    }

    int64_t get_int(const std::string& k, int64_t def = 0) const {
        if (!has(k)) return def;
        const auto& v = oval.at(k);
        return v.is_number() ? static_cast<int64_t>(std::llround(v.nval)) : def;
    }

    double get_double(const std::string& k, double def = 0.0) const {
        if (!has(k)) return def;
        const auto& v = oval.at(k);
        return v.is_number() ? v.nval : def;
    }

    bool get_bool(const std::string& k, bool def = false) const {
        if (!has(k)) return def;
        const auto& v = oval.at(k);
        return v.is_bool() ? v.bval : def;
    }
};

class Parser {
public:
    explicit Parser(const std::string& src) : src_(src), pos_(0) {}

    Value parse() {
        skip_ws();
        Value v = parse_value();
        skip_ws();
        if (pos_ != src_.size()) {
            throw std::runtime_error("Unexpected trailing characters in JSON at pos " + std::to_string(pos_));
        }
        return v;
    }

private:
    const std::string& src_;
    size_t pos_;

    void skip_ws() {
        while (pos_ < src_.size() &&
               (src_[pos_] == ' ' || src_[pos_] == '\t' || src_[pos_] == '\n' || src_[pos_] == '\r')) {
            ++pos_;
        }
    }

    char peek() const {
        if (pos_ >= src_.size()) throw std::runtime_error("Unexpected end of JSON input");
        return src_[pos_];
    }

    Value parse_value() {
        skip_ws();
        char c = peek();
        if (c == '{') return parse_object();
        if (c == '[') return parse_array();
        if (c == '"') return Value::make_str(parse_string());
        if (c == 't') return parse_literal("true", Value::make_bool(true));
        if (c == 'f') return parse_literal("false", Value::make_bool(false));
        if (c == 'n') return parse_literal("null", Value::make_null());
        if (c == '-' || (c >= '0' && c <= '9')) return parse_number();
        throw std::runtime_error(std::string("Invalid JSON token '") + c + "' at pos " + std::to_string(pos_));
    }

    Value parse_literal(const char* lit, Value val) {
        for (size_t i = 0; lit[i]; ++i) {
            if (pos_ >= src_.size() || src_[pos_] != lit[i]) {
                throw std::runtime_error(std::string("Expected literal ") + lit);
            }
            ++pos_;
        }
        return val;
    }

    std::string parse_string() {
        if (peek() != '"') throw std::runtime_error("Expected '\"'");
        ++pos_;
        std::string out;
        while (pos_ < src_.size()) {
            char c = src_[pos_++];
            if (c == '"') return out;
            if (c == '\\') {
                if (pos_ >= src_.size()) throw std::runtime_error("Unterminated escape in JSON string");
                char e = src_[pos_++];
                switch (e) {
                    case '"': out.push_back('"'); break;
                    case '\\': out.push_back('\\'); break;
                    case '/': out.push_back('/'); break;
                    case 'b': out.push_back('\b'); break;
                    case 'f': out.push_back('\f'); break;
                    case 'n': out.push_back('\n'); break;
                    case 'r': out.push_back('\r'); break;
                    case 't': out.push_back('\t'); break;
                    case 'u': {
                        if (pos_ + 4 > src_.size()) throw std::runtime_error("Bad \\u escape");
                        unsigned int cp = 0;
                        for (int k = 0; k < 4; ++k) {
                            char h = src_[pos_++];
                            cp <<= 4;
                            if (h >= '0' && h <= '9') cp |= static_cast<unsigned int>(h - '0');
                            else if (h >= 'a' && h <= 'f') cp |= static_cast<unsigned int>(h - 'a' + 10);
                            else if (h >= 'A' && h <= 'F') cp |= static_cast<unsigned int>(h - 'A' + 10);
                            else throw std::runtime_error("Bad hex digit in \\u escape");
                        }
                        if (cp < 0x80) {
                            out.push_back(static_cast<char>(cp));
                        } else if (cp < 0x800) {
                            out.push_back(static_cast<char>(0xC0 | (cp >> 6)));
                            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
                        } else {
                            out.push_back(static_cast<char>(0xE0 | (cp >> 12)));
                            out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
                            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
                        }
                        break;
                    }
                    default: throw std::runtime_error("Unsupported escape sequence");
                }
            } else {
                out.push_back(c);
            }
        }
        throw std::runtime_error("Unterminated JSON string");
    }

    Value parse_number() {
        size_t start = pos_;
        if (src_[pos_] == '-') ++pos_;
        if (pos_ >= src_.size() || src_[pos_] < '0' || src_[pos_] > '9') {
            throw std::runtime_error("Malformed JSON number");
        }
        while (pos_ < src_.size() && src_[pos_] >= '0' && src_[pos_] <= '9') ++pos_;
        if (pos_ < src_.size() && src_[pos_] == '.') {
            ++pos_;
            if (pos_ >= src_.size() || src_[pos_] < '0' || src_[pos_] > '9') {
                throw std::runtime_error("Malformed JSON fractional number");
            }
            while (pos_ < src_.size() && src_[pos_] >= '0' && src_[pos_] <= '9') ++pos_;
        }
        if (pos_ < src_.size() && (src_[pos_] == 'e' || src_[pos_] == 'E')) {
            ++pos_;
            if (pos_ < src_.size() && (src_[pos_] == '+' || src_[pos_] == '-')) ++pos_;
            if (pos_ >= src_.size() || src_[pos_] < '0' || src_[pos_] > '9') {
                throw std::runtime_error("Malformed JSON exponent");
            }
            while (pos_ < src_.size() && src_[pos_] >= '0' && src_[pos_] <= '9') ++pos_;
        }
        std::string sub = src_.substr(start, pos_ - start);
        char* endp = nullptr;
        double d = std::strtod(sub.c_str(), &endp);
        if (endp != sub.c_str() + sub.size()) {
            throw std::runtime_error("Failed parsing JSON number: " + sub);
        }
        return Value::make_num(d);
    }

    Value parse_array() {
        ++pos_; // '['
        Array arr;
        skip_ws();
        if (peek() == ']') {
            ++pos_;
            return Value::make_array(std::move(arr));
        }
        while (true) {
            arr.push_back(parse_value());
            skip_ws();
            char c = peek();
            if (c == ']') {
                ++pos_;
                break;
            }
            if (c != ',') throw std::runtime_error("Expected ',' or ']' in JSON array");
            ++pos_;
        }
        return Value::make_array(std::move(arr));
    }

    Value parse_object() {
        ++pos_; // '{'
        Object obj;
        skip_ws();
        if (peek() == '}') {
            ++pos_;
            return Value::make_object(std::move(obj));
        }
        while (true) {
            skip_ws();
            std::string key = parse_string();
            skip_ws();
            if (peek() != ':') throw std::runtime_error("Expected ':' in JSON object");
            ++pos_;
            obj[std::move(key)] = parse_value();
            skip_ws();
            char c = peek();
            if (c == '}') {
                ++pos_;
                break;
            }
            if (c != ',') throw std::runtime_error("Expected ',' or '}' in JSON object");
            ++pos_;
        }
        return Value::make_object(std::move(obj));
    }
};

inline Value parse(const std::string& src) {
    Parser p(src);
    return p.parse();
}

inline void write_escaped(std::ostringstream& os, const std::string& s) {
    os << '"';
    for (unsigned char c : s) {
        switch (c) {
            case '"': os << "\\\""; break;
            case '\\': os << "\\\\"; break;
            case '\b': os << "\\b"; break;
            case '\f': os << "\\f"; break;
            case '\n': os << "\\n"; break;
            case '\r': os << "\\r"; break;
            case '\t': os << "\\t"; break;
            default:
                if (c < 0x20) {
                    char buf[8];
                    std::snprintf(buf, sizeof(buf), "\\u%04x", static_cast<unsigned int>(c));
                    os << buf;
                } else {
                    os << static_cast<char>(c);
                }
        }
    }
    os << '"';
}

inline void dump_impl(std::ostringstream& os, const Value& v, int indent, int depth) {
    switch (v.type) {
        case Value::Type::Null: os << "null"; break;
        case Value::Type::Bool: os << (v.bval ? "true" : "false"); break;
        case Value::Type::Number: {
            if (!std::isfinite(v.nval)) {
                os << "null";
            } else if (std::fabs(v.nval - std::llround(v.nval)) < 1e-12 &&
                       std::fabs(v.nval) < 9e15) {
                os << std::llround(v.nval);
            } else {
                char buf[64];
                std::snprintf(buf, sizeof(buf), "%.6g", v.nval);
                os << buf;
            }
            break;
        }
        case Value::Type::String: write_escaped(os, v.sval); break;
        case Value::Type::Array: {
            os << '[';
            for (size_t i = 0; i < v.aval.size(); ++i) {
                if (i > 0) os << ',';
                if (indent > 0 && !v.aval.empty() &&
                    (v.aval[i].is_object() || v.aval[i].is_array())) {
                    os << '\n' << std::string((depth + 1) * indent, ' ');
                }
                dump_impl(os, v.aval[i], indent, depth + 1);
            }
            os << ']';
            break;
        }
        case Value::Type::Object: {
            os << '{';
            bool first = true;
            for (const auto& [k, val] : v.oval) {
                if (!first) os << ',';
                first = false;
                if (indent > 0) os << '\n' << std::string((depth + 1) * indent, ' ');
                write_escaped(os, k);
                os << (indent > 0 ? ": " : ":");
                dump_impl(os, val, indent, depth + 1);
            }
            if (indent > 0 && !v.oval.empty()) {
                os << '\n' << std::string(depth * indent, ' ');
            }
            os << '}';
            break;
        }
    }
}

inline std::string dump(const Value& v, int indent = 0) {
    std::ostringstream os;
    dump_impl(os, v, indent, 0);
    return os.str();
}

} // namespace cf::json
