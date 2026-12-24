import sys
sys.path.insert(0, 'tools/diagram')
from seq import seq

s = seq(
    ('생산자 (Readable)', '소비자 (res)'),
    [
        (0, ['① 청크 쓰기', 'write(chunk)'], 'box'),
        (1, ['② 버퍼가 가득 참', '≥ highWaterMark'], 'bad'),
        (0, ['③ false 받고', 'pause()'], 'bad'),
        (1, ['④ 버퍼 비움', 'drain 발생'], 'ok'),
        (0, ['⑤ resume()', '다시 쓰기'], 'ok'),
    ],
    [(0, 1, '청크', 'flow'), (1, 2, 'false', 'flowr'), (2, 3, '기다림', 'flow'), (3, 4, 'drain', 'flow')],
    '소비자가 따라오지 못하면 생산자가 쓰기를 멈춘다',
)
open('tools/diagram/src/be-nodejs/unit05/backpressure-timeline.svg', 'w').write(s)
