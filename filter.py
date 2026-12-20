#!/usr/bin/python3
# -*- coding: utf-8 -*-

import json
import os
import re

import click
import coloredlogs
from libs.decorator import withlog


@click.group()
@click.option('-l', '--level', type=click.Choice(['CRITICAL', 'ERROR', 'WARNING', 'INFO', 'DEBUG']), help='log level',
              default='INFO')
def cli(level: str):
    coloredlogs.install(milliseconds=True,
                        level=level,
                        fmt='%(asctime)s:%(msecs)03d %(levelname)s %(programname)s::%(name)s [%(process)d] %(message)s',
                        field_styles={'asctime': {'color': 'green'},
                                      'msecs': {'color': 'green'},
                                      'hostname': {'color': 'red'},
                                      'levelname': {'bold': True, 'color': 'magenta'},
                                      'name': {'faint': True, 'color': 'blue'},
                                      'programname': {'bold': True, 'color': 'cyan'},
                                      'process': {'faint': True, 'color': 'green'},
                                      'username': {'color': 'yellow'}},
                        level_styles={'critical': {'bold': True, 'color': 'red'},
                                      'debug': {'color': 'cyan'},
                                      'error': {'color': 'red'},
                                      'info': {'bright': True, 'color': 'white'},
                                      'notice': {'color': 'magenta'},
                                      'spam': {'color': 'green', 'faint': True},
                                      'success': {'bold': True, 'color': 'green'},
                                      'verbose': {'color': 'blue'},
                                      'warning': {'bright': True, 'color': 'yellow'}})


RE_OEIS_ID = re.compile(r'A\d+')


def read_result(filename):
    with open(filename, encoding='utf-8-sig') as source:
        return json.load(source)


def write_result(filename, result):
    with click.open_file(filename, 'w', encoding='utf-8', atomic=True) as output:
        json.dump(result, output)


@cli.command('clean')
@click.argument('folder', type=click.Path(exists=True, file_okay=False), default='data/detail')
def _filter_results(folder):
    """Filter results

    Remove all sequences with no valid formula"""

    def check(_single_result: dict) -> bool:
        return bool(_single_result.get('formula') and _single_result.get('data'))

    @withlog
    def filter_results(_result_folder: str, **kwargs):
        logger = kwargs.get('logger')

        __remove_cnt, __clean_cnt, __total_cnt = 0, 0, sum(
            name.endswith('.json') for _, _, filenames in os.walk(_result_folder)
            for name in filenames)
        __flag: bool = True

        while __flag:
            __flag = False
            __id_set: set = set()
            for dir_path, _, filenames in os.walk(_result_folder):
                __id_set = __id_set.union(
                    x.removesuffix('.json') for x in filter(lambda x: x.endswith('.json'), filenames))

            for dir_path, _, filenames in os.walk(_result_folder):
                for name in filter(lambda x: x.endswith('.json'), filenames):
                    filename = os.path.join(dir_path, name)
                    logger.debug(f'reading {filename}')
                    now_json = read_result(filename)
                    if not check(now_json):
                        logger.debug(
                            f'remove {filename} because of failing check')
                        os.remove(filename)
                        __remove_cnt += 1
                        __flag = True
                    else:
                        # merge multi-line formula
                        formula_list: list[str] = []
                        multiline_formula: str = ''
                        for formula in now_json['formula']:
                            if formula.endswith('(Start)'):
                                multiline_formula += formula
                            elif formula.endswith('(End)'):
                                formula_list.append(multiline_formula+formula)
                                multiline_formula = ''
                            elif multiline_formula:
                                multiline_formula += formula
                            else:
                                formula_list.append(formula)

                        if multiline_formula:
                            raise RuntimeError('Parse error')

                        new_formulas: list[str] = list(
                            filter(lambda x: all(i in __id_set for i in re.findall(RE_OEIS_ID, x)), formula_list))
                        if new_formulas:
                            if now_json['formula'] != new_formulas:
                                __clean_cnt += 1
                                now_json['formula'] = new_formulas
                                write_result(filename, now_json)
                        else:
                            logger.debug(
                                f'remove {filename} because of no valid formula')
                            os.remove(filename)
                            __remove_cnt += 1
                            __flag = True

        logger.info(f'{__remove_cnt} / {__total_cnt} result(s) removed')
        logger.info(f'{__clean_cnt} / {__total_cnt} result(s) cleaned')

    filter_results(click.format_filename(folder))


@cli.command('rmbad')
@click.argument('folder', type=click.Path(exists=True, file_okay=False), default='data/detail')
def _remove_bad_results(folder):
    """Remove bad results"""

    @withlog
    def remove_bad_results(_result_folder: str, **kwargs):
        logger = kwargs.get('logger')

        __remove_cnt, __total_cnt = 0, 0
        for dir_path, _, filenames in os.walk(_result_folder):
            for name in filter(lambda x: x.endswith('.json'), filenames):
                filename = os.path.join(dir_path, name)
                __total_cnt += 1
                try:
                    result = read_result(filename)
                    number = int(name.removeprefix('A').removesuffix('.json'))
                    valid = isinstance(result, dict) and result.get('number') == number
                except ValueError:
                    valid = False
                if not valid:
                    os.remove(filename)
                    __remove_cnt += 1
        logger.info(f'{__remove_cnt} / {__total_cnt} bad result(s) removed')

    remove_bad_results(click.format_filename(folder))


@cli.command('reduce')
@click.option('-k', '--key', required=True, multiple=True, help='Key which will be removed')
@click.argument('folder', type=click.Path(exists=True, file_okay=False), default='data/detail')
def _reduce_results(key: tuple[str, ...], folder):
    """Remove some keys in results"""

    @withlog
    def reduce_results(_key_removed: set[str], _result_folder: str, **kwargs):
        logger = kwargs.get('logger')

        for dir_path, _, filenames in os.walk(_result_folder):
            for name in filter(lambda x: x.endswith('.json'), filenames):
                filename = os.path.join(dir_path, name)
                result = read_result(filename)
                write_result(filename, {k: v for k, v in result.items() if k not in _key_removed})

    reduce_results(set(key), click.format_filename(folder))


if __name__ == '__main__':
    cli()
