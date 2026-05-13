""" Unit testing """

import os
import pytest
from pydantic import ValidationError

from data import (
    extract_function_name,
    extract_global_symbol,
    AsmFunctionData,
    NameTypePair,
    FunctionDetails,
    AsmDataSerializer,
)

class TestDataExtraction:
    """ For testing """

    @pytest.mark.parametrize(
        "asm_line,expected_function_name",
        [
            # Single tab white spaces
            (".type	sub_3000, @function", "sub_3000"),
            # Multi tab white spaces
            (".type			sub_1000,		@function", "sub_1000"),
            # Single space white spaces
            (".type testfunc1, @function", "testfunc1"),
            # Multi space white spaces
            (".type       testfunc2,     @function", "testfunc2"),
            # Mix spaces
            (".type   	  testfunc3  ,	  	@function", "testfunc3"),
            # Bad type
            (".notcorrect testfunc4, @function", None),
            # Bad function name
            (".type test func 5, @function", None),
            # Bad function keyword
            (".type testfunc6, @progbits", None),
        ],
    )
    def test_extract_function_name(self, asm_line: str, expected_function_name: str | None):
        """ For testing """
        func_name = extract_function_name(asm_line=asm_line)
        assert func_name == expected_function_name


    @pytest.mark.parametrize(
        "asm_line,expected_global_symbol",
        [
            # Single tab white spaces
            (".globl	symbol_1000", "symbol_1000"),
            # Multi tab white spaces
            (".globl			symbol_2000", "symbol_2000"),
            # Single space white spaces
            (".globl symbol_3000", "symbol_3000"),
            # Multi space white spaces
            (".globl       symbol_4000", "symbol_4000"),
            # Mix spaces
            (".globl   	  symbol_5000", "symbol_5000"),
            # Bad keyword
            (".notglobl symbol_6000", None),
            # Missing symbol
            (".globl", None),
        ],
    )
    def test_extract_global_symbol(self, asm_line: str, expected_global_symbol: str | None):
        """ For testing """
        global_symbol = extract_global_symbol(asm_line=asm_line)
        assert global_symbol == expected_global_symbol


class TestDataOutput:
    """ Tests for AsmFunctionData output formatting """

    @pytest.mark.parametrize(
        "assembly_name,function_details",
        [
            # Minimal data
            ("sub_1000", {
                "name": "sub_1000",
                "description": "",
                "return_type": "",
                "parameters": [],
                "variables": [],
            }),
            # With description and return type
            ("sub_2000", {
                "name": "process_data",
                "description": "Processes input data",
                "return_type": "int",
                "parameters": [],
                "variables": [],
            }),
            # With parameters
            ("sub_3000", {
                "name": "calculate",
                "description": "Calculates result",
                "return_type": "int",
                "parameters": [
                    NameTypePair(name="x", vtype="int"),
                    NameTypePair(name="y", vtype="int"),
                ],
                "variables": [
                    NameTypePair(name="result", vtype="int"),
                ],
            }),
            # Full function with multiple params and vars
            ("sub_4000", {
                "name": "complex_func",
                "description": "Complex processing function",
                "return_type": "ptr",
                "parameters": [
                    NameTypePair(name="buffer", vtype="ptr"),
                    NameTypePair(name="size", vtype="long"),
                    NameTypePair(name="flags", vtype="int"),
                ],
                "variables": [
                    NameTypePair(name="offset", vtype="long"),
                    NameTypePair(name="temp", vtype="int"),
                    NameTypePair(name="status", vtype="int"),
                ],
            }),
        ],
    )
    def test_asm_function_data_str_output(self, assembly_name, function_details):
        """ Test AsmFunctionData string representation with various data """
        func_data = AsmFunctionData(assembly_name)
        func_data.function_details.name = function_details["name"]
        func_data.function_details.description = function_details["description"]
        func_data.function_details.return_type = function_details["return_type"]
        func_data.function_details.parameters = function_details["parameters"]
        func_data.function_details.variables = function_details["variables"]

        output = str(func_data)

        assert assembly_name in output
        assert function_details["name"] in output
        if function_details["description"]:
            assert function_details["description"] in output
        if function_details["return_type"]:
            assert function_details["return_type"] in output


class TestFunctionDetailsValidation:
    """ Tests for FunctionDetails field validation """

    @pytest.mark.parametrize(
        "name",
        [
            "ProcessBuffer",
            "ValidateChecksum",
            "Calculate",
            "X",
            "ParseHeader",
            "A" * 42,  # Max length
        ],
    )
    def test_function_name_valid_camel_case(self, name):
        """ Test valid CamelCase function names """
        func_details = FunctionDetails(name=name)
        assert func_details.name == name

    @pytest.mark.parametrize(
        "name,error_pattern",
        [
            ("processBuffer", "must start with uppercase"),
            ("1ProcessBuffer", "must start with uppercase"),
            ("A" * 43, "string_too_long"),
        ],
    )
    def test_function_name_invalid(self, name, error_pattern):
        """ Test invalid function names """
        with pytest.raises((ValueError, ValidationError), match=error_pattern):
            FunctionDetails(name=name)

    @pytest.mark.parametrize(
        "name",
        [
            "Process_Buffer",
            "Process-Buffer",
            "Process Buffer",
        ],
    )
    def test_function_name_alphanumeric_only(self, name):
        """ Test function name contains only alphanumeric characters """
        with pytest.raises(ValueError, match="alphanumeric characters"):
            FunctionDetails(name=name)

    def test_function_name_empty_allowed(self):
        """ Test empty function name is allowed as default """
        func_details = FunctionDetails(name="")
        assert func_details.name == ""

    @pytest.mark.parametrize(
        "description",
        [
            "This is the first sentence. This is the second sentence.",
            "Is this a question? This is a statement.",
            "This is exciting! This is calm.",
        ],
    )
    def test_description_exactly_two_sentences(self, description):
        """ Test valid 2-sentence descriptions """
        func_details = FunctionDetails(description=description)
        assert func_details.description == description

    @pytest.mark.parametrize(
        "description",
        [
            "This is only one sentence.",
            "First sentence. Second sentence. Third sentence.",
            "No ending punctuation",
            "Missing periods",
        ],
    )
    def test_description_not_exactly_two_sentences(self, description):
        """ Test description validation fails with wrong sentence count """
        with pytest.raises(ValueError, match="exactly 2 sentences"):
            FunctionDetails(description=description)

    def test_description_empty_allowed(self):
        """ Test empty description is allowed as default """
        func_details = FunctionDetails(description="")
        assert func_details.description == ""

    def test_function_details_full_validation(self):
        """ Test FunctionDetails with all fields valid """
        func_details = FunctionDetails(
            name="ProcessData",
            docstring="Processes the data buffer.",
            description="Validates input boundaries. Extracts metadata from buffer.",
            return_type="int",
            parameters=[
                NameTypePair(name="buffer", vtype="ptr"),
                NameTypePair(name="size", vtype="long"),
            ],
            variables=[
                NameTypePair(name="offset", vtype="int"),
            ],
        )
        assert func_details.name == "ProcessData"
        assert func_details.return_type == "int"
        assert len(func_details.parameters) == 2
        assert len(func_details.variables) == 1


class TestAsmDataSerializer:
    """ Tests for AsmDataSerializer including memory directory handling """

    @pytest.mark.parametrize(
        "asm_file,expected_path",
        [
            ("test_program.s", os.path.join("memory", "test_program.s.json")),
            ("program.s", os.path.join("memory", "program.s.json")),
            ("path/to/program.s", os.path.join("memory", "program.s.json")),
        ],
    )
    def test_serializer_path_construction(self, tmp_path, asm_file, expected_path):
        """ Test that serializer constructs correct path with memory directory """
        original_cwd = os.getcwd()
        os.chdir(tmp_path)

        try:
            serializer = AsmDataSerializer(asm_file)

            # Memory directory should be created
            assert os.path.exists("memory")
            assert os.path.isdir("memory")

            # Path should include memory directory
            assert "memory" in serializer.asm_serialize_path
            assert serializer.asm_serialize_path == expected_path
        finally:
            os.chdir(original_cwd)

    @pytest.mark.parametrize(
        "function_count",
        [1, 2, 5],
    )
    def test_serializer_roundtrip(self, tmp_path, function_count):
        """ Test serialization and deserialization roundtrip """
        original_cwd = os.getcwd()
        os.chdir(tmp_path)

        try:
            # Create test data
            asm_functions = {
                f"func{i}": AsmFunctionData(f"func{i}")
                for i in range(function_count)
            }

            asm_functions["func0"].is_global = True
            asm_functions["func0"].function_details = FunctionDetails(
                name="ProcessBuffer",
                description="First sentence. Second sentence.",
                return_type="int",
                parameters=[NameTypePair(name="buf", vtype="ptr")],
                variables=[NameTypePair(name="idx", vtype="int")],
            )

            # Serialize
            serializer = AsmDataSerializer("test.s")
            serializer.serialize_all(asm_functions)

            # Verify file exists in memory directory
            assert os.path.exists(serializer.asm_serialize_path)

            # Deserialize
            deserialized = serializer.deserialize_all()

            # Verify data integrity
            assert len(deserialized) == function_count
            assert "func0" in deserialized
            assert deserialized["func0"].is_global
            assert deserialized["func0"].function_details.name == "ProcessBuffer"
            assert deserialized["func0"].function_details.return_type == "int"
            assert len(deserialized["func0"].function_details.parameters) == 1
            assert len(deserialized["func0"].function_details.variables) == 1
        finally:
            os.chdir(original_cwd)

    def test_serializer_deserialize_missing_file(self, tmp_path):
        """ Test deserialize returns None when cache file doesn't exist """
        original_cwd = os.getcwd()
        os.chdir(tmp_path)

        try:
            serializer = AsmDataSerializer("nonexistent.s")
            result = serializer.deserialize_all()

            assert result is None
        finally:
            os.chdir(original_cwd)
