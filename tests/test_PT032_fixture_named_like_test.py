import ast
from textwrap import dedent

from flake8_plugin_utils import assert_error, assert_not_error

from flake8_pytest_style.config import DEFAULT_CONFIG
from flake8_pytest_style.errors import FixtureNamedLikeTest
from flake8_pytest_style.visitors import FixturesVisitor

_CONFIG_WITH_PARENS = DEFAULT_CONFIG._replace(fixture_parentheses=True)


def test_ok_regular_test_function():
    code = """
        def test_something():
            assert True
    """
    assert_not_error(FixturesVisitor, code, config=DEFAULT_CONFIG)


def test_ok_normal_fixture():
    code = """
        import pytest

        @pytest.fixture
        def my_fixture():
            return 1
    """
    assert_not_error(FixturesVisitor, code, config=DEFAULT_CONFIG)


def test_ok_fixture_starting_with_test_without_underscore():
    code = """
        import pytest

        @pytest.fixture
        def testing_helper():
            return 1
    """
    assert_not_error(FixturesVisitor, code, config=DEFAULT_CONFIG)


def test_error_fixture_without_parens():
    code = """
        import pytest

        @pytest.fixture
        def test_login():
            return 1
    """
    assert_error(
        FixturesVisitor,
        code,
        FixtureNamedLikeTest,
        name="test_login",
        config=DEFAULT_CONFIG,
    )


def test_error_fixture_with_parens():
    code = """
        import pytest

        @pytest.fixture()
        def test_login():
            return 1
    """
    assert_error(
        FixturesVisitor,
        code,
        FixtureNamedLikeTest,
        name="test_login",
        config=_CONFIG_WITH_PARENS,
    )


def test_error_fixture_with_kwargs():
    code = """
        import pytest

        @pytest.fixture(scope="module", name="login")
        def test_login():
            return 1
    """
    assert_error(
        FixturesVisitor,
        code,
        FixtureNamedLikeTest,
        name="test_login",
        config=DEFAULT_CONFIG,
    )


def test_error_async_fixture():
    code = """
        import pytest

        @pytest.fixture
        async def test_async_login():
            return 1
    """
    assert_error(
        FixturesVisitor,
        code,
        FixtureNamedLikeTest,
        name="test_async_login",
        config=DEFAULT_CONFIG,
    )


def test_error_yield_fixture():
    code = """
        import pytest

        @pytest.yield_fixture
        def test_yield_login():
            yield 1
            return
    """
    visitor = FixturesVisitor(config=DEFAULT_CONFIG)
    visitor.visit(ast.parse(dedent(code)))
    pt032_errors = [e for e in visitor.errors if isinstance(e, FixtureNamedLikeTest)]
    assert len(pt032_errors) == 1
    assert pt032_errors[0].message == FixtureNamedLikeTest.formatted_message(
        name="test_yield_login"
    )


def test_error_class_method_fixture():
    code = """
        import pytest

        class TestSuite:
            @pytest.fixture
            def test_helper(self):
                return 1
    """
    assert_error(
        FixturesVisitor,
        code,
        FixtureNamedLikeTest,
        name="test_helper",
        config=DEFAULT_CONFIG,
    )
