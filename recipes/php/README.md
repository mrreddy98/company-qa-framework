# Test a PHP app

For Laravel, Symfony, WordPress plugins or plain PHP. **Developers own these tests**; an SDET helps. Tests of the running API, load and security come from [api-any](../api-any/README.md); read that page next.

## Set up

```bash
composer require --dev phpunit/phpunit:^12.5 phpstan/phpstan:^2.4
```

Coverage needs the PCOV or Xdebug extension, for example `sudo apt install php8.3-pcov`. Copy `example/phpunit.xml`, commit `composer.lock`, and add `vendor/`, `reports/` and `.phpunit.cache/` to `.gitignore`.

| Test | Where |
| :--- | :--- |
| Unit | `tests/Unit/` |
| Integration, with a real test database | `tests/Integration/` (Laravel: `tests/Feature/`) |

## Write the first test

```php
#[DataProvider('totals')]
public function testTotal(array $lines, int $expectedCents): void
{
    self::assertSame($expectedCents, OrderTotal::of($lines));
}

public static function totals(): iterable
{
    yield '[P0] exactly at discount' => [[new Line(10_000, 1)], 9_000];
}
```

A PHP method name cannot contain `[P0]`, and the report ignores `#[TestDox]`. So put the label in the name of the data set, as above.

| Good | Bad |
| :--- | :--- |
| `assertSame(9000, $total)` | `assertEquals`, which accepts `"9000"` and `9000.0` |
| Money as whole cents (`int`) | `float` |
| `declare(strict_types=1);` in every file | PHP changing `"10"` to `10` for you |
| A timeout on Guzzle and cURL calls | The default, which may wait forever |

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

**Pest** runs on PHPUnit and takes the same report options: `vendor/bin/pest --log-junit ...`.

**Tested here:** PHP 8.3 with PHPUnit 12.5.50 and PCOV on Linux. Packagist could not be reached: PHPUnit was installed from its Git tag, so `composer install`, the lock file and PHPStan are unproven. PHPUnit 13 needs PHP 8.4.
